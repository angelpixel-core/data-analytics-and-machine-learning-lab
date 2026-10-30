# Construyendo un Motor de Conciliación Multi-Fuente: De Extractos Bancarios a Pipelines Analíticos con DuckDB y Window Functions

**Autor:** Angel Szymczak  
**Rol:** Senior Backend Engineer & Applied Analytics Practitioner  
**Stack:** Python 3.11+, DuckDB, SQL (OLAP), Polars, Parquet  
**Lectura:** ~9 minutos  

---

## 1. El Problema Oculto de la Conciliación en Fintech

En plataformas de pagos transfronterizos y marketplaces financieros, la integridad transaccional suele darse por sentada a nivel de base de datos relacional (OLTP). Diseñamos servicios idempotentes, aseguramos transacciones ACID mediante bloques `BEGIN/COMMIT` y manejamos reintentos exponenciales con colas asíncronas. Sin embargo, la realidad financiera diverge de la técnica en cuanto interviene un proveedor externo (adquirentes locales, pasarelas globales como PayPal o proveedores FX como Wise).

El desafío real no es si el registro se persistió en PostgreSQL, sino **responder a preguntas de conciliación contable**:
1. ¿El dinero reportado en nuestro *Core Ledger* ingresó exactamente en la cuenta del proveedor?
2. ¿Qué porcentaje de transacciones sufre *Settlement Lag* (desfase temporal superior a 24 horas)?
3. ¿Cuánto capital se erosiona por desvíos en comisiones ocultas (*Fee Drift*) o fluctuaciones de tipo de cambio (*FX Slippage*) no capturadas al momento de la orden?
4. ¿Existen transacciones huérfanas en los extractos externos porque falló la entrega de un webhook?

En este artículo detallo la arquitectura de un **laboratorio de conciliación multi-fuente** que une la perspectiva de auditoría financiera con la ingeniería de datos moderna, reemplazando scripts frágiles por un motor analítico columnar sobre DuckDB.

---

## 2. Topología de Datos y Tipos de Discrepancias

Para replicar escenarios de producción sin exponer información confidencial, construimos un generador determinista (`src/reconciliation/reconciliation_engine/infrastructure/generators/synthetic_data_generator.py`) que inyecta anomalías controladas sobre una distribución estadística realista:

```mermaid
flowchart TD
    subgraph Ingestion [1. Generación e Ingestión]
        L["Core Ledger (OLTP)<br/>amount_cents (Minor Units)"]
        P["PayPal Statement<br/>gross/fee/net cents"]
        W["Wise Statement<br/>source/target cents + FX"]
    end

    subgraph Storage [2. Almacenamiento Columnar]
        L --> PkgL["core_ledger.parquet"]
        P --> PkgP["paypal_statement.parquet"]
        W --> PkgW["wise_statement.parquet"]
    end

    subgraph Engine [3. Motor DuckDB]
        PkgL --> Join["FULL OUTER JOIN on tx_ref"]
        PkgP --> Join
        PkgW --> Join
        Join --> Class["Audit Classification (6 Estados)"]
        Class --> Win["Window Functions Analytics<br/>- Running Variance (SUM OVER)<br/>- Cumulative Anomalies<br/>- Severity Rank (DENSE_RANK)"]
    end

    subgraph Outputs [4. Entregables]
        Win --> ParquetOut["reconciled_movements.parquet"]
        Win --> ExcelModel["Excel Audit Model (.xlsx)"]
        Win --> TestValidation["Validación vs Ground Truth (100%)"]
    end
```

### Categorías de Auditoría Modeladas

* **`EXACT_MATCH` (~70%):** Coincidencia exacta de identificador relacional (`tx_ref`), monto idéntico dentro de un delta de 1 centavo y latencia de liquidación menor a 24 horas.
* **`SETTLEMENT_LAG` (~10%):** Pagos procesados correctamente pero liquidados entre 24 y 72 horas después por tiempos de compensación bancaria o revisiones manuales.
* **`FEE_DRIFT` (~8%):** El adquirente dedujo un *fee* significativamente superior al estimado en el momento del checkout (por ejemplo, cargos por tarjetas corporativas internacionales o comisiones bancarias intermedias no categorizadas).
* **`FX_SLIPPAGE` (~7%):** Operaciones multidivisa donde el tipo de cambio aplicado al liquidar difirió de la cotización bloqueada, generando desajustes de balance.
* **`ORPHAN_LEDGER` / `ORPHAN_PROVIDER` (~5%):** Registros presentes en una única fuente (errores de red, fallos de encolado de webhooks o transferencias manuales directas en el portal del proveedor).

---

## 3. Del Excel Operativo al Motor OLAP Columnar

En las operaciones diarias de back-office contable, el primer punto de contacto suele ser una hoja de cálculo. Diseñamos un modelo automatizado en Excel ([`docs/showcase/Fintech_Reconciliation_Audit_Model.xlsx`](../showcase/Fintech_Reconciliation_Audit_Model.xlsx)) empleando fórmulas vivas de cruce (`COUNTA`, `COUNTIF`, `SUMIF`), tarjetas KPI ejecutivas y una fórmula anidada multicondicional para dar visibilidad inmediata al equipo de operaciones:

```excel
=IF(G4="NOT_FOUND", "ORPHAN_LEDGER",
    IF(ABS(K4)>1.0, "FX_SLIPPAGE",
    IF(ABS(I4)>(ABS(E4)*0.05), "FEE_DRIFT",
    IF(ABS(K4)>0.01, "SETTLEMENT_LAG", "EXACT_MATCH"))))
```

### El Cuello de Botella de Escala

Si bien Excel es ideal para explorar cientos de transacciones o auditar casos puntuales con formato condicional semafórico, se vuelve inviable cuando el volumen escala a cientos de miles o millones de movimientos mensuales. Intentar realizar cruces matriciales y sumas acumuladas (*running totals*) en hojas ofimáticas provoca saturación de memoria y falta de reproducibilidad.

Aquí es donde entra el paradigma **OLAP (Online Analytical Processing)** utilizando **DuckDB** sobre archivos **Parquet** in-process.

---

## 4. Arquitectura de Consultas con CTEs y Window Functions

El motor SQL ([`reconcile_movements.sql`](../src/reconciliation/infrastructure/persistence/sql/reconcile_movements.sql)) estructura el pipeline de transformación en etapas modulares:

### Decisión de Ingeniería: Céntimos Enteros (*Minor Currency Units*)

Para evitar errores de redondeo de coma flotante binaria (típicos de IEEE 754 como `0.1 + 0.2 = 0.30000000000000004`), todos los importes y comisiones se modelan internamente como enteros en céntimos (`amount_cents`, `gross_amount_cents`, `fee_cents`). La conversión decimal a moneda se posterga estrictamente a la proyección final (`ROUND(cents / 100.0, 2)`).

### Paso 1: Normalización de Proveedores Heterogéneos

Cada proveedor expone los datos bajo contratos distintos: PayPal entrega montos brutos, comisiones negativas y montos netos, mientras que Wise maneja monedas de origen/destino y tasas de conversión dinámicas. Las primeras CTEs homogeneizan el contrato de columnas:

```sql
WITH normalized_paypal AS (
    SELECT
        reference_id AS tx_ref,
        transaction_id AS provider_tx_id,
        'PAYPAL' AS provider,
        CAST(date AS TIMESTAMP) AS provider_timestamp,
        currency,
        CAST(gross_amount_cents AS BIGINT) AS provider_gross_cents,
        CAST(fee_amount_cents AS BIGINT) AS provider_fee_cents,
        CAST(net_amount_cents AS BIGINT) AS provider_net_cents,
        1.0 AS fx_applied_rate
    FROM read_parquet('projects/proj-01-reconciliation/data/raw/paypal_statement.parquet')
),
normalized_wise AS (
    SELECT
        merchant_reference AS tx_ref,
        transfer_id AS provider_tx_id,
        'WISE' AS provider,
        CAST(created_on AS TIMESTAMP) AS provider_timestamp,
        source_currency AS currency,
        CAST(source_amount_cents AS BIGINT) AS provider_gross_cents,
        -CAST(fee_cents AS BIGINT) AS provider_fee_cents,
        CAST(source_amount_cents - fee_cents AS BIGINT) AS provider_net_cents,
        CAST(exchange_rate AS DOUBLE) AS fx_applied_rate
    FROM read_parquet('projects/proj-01-reconciliation/data/raw/wise_statement.parquet')
)
```

### Paso 2: Cruce Bidireccional Completo (FULL OUTER JOIN)

Para capturar tanto cobros no reportados en el ledger como movimientos del ledger que nunca impactaron en el extracto, utilizamos un `FULL OUTER JOIN`:

```sql
matched_movements AS (
    SELECT
        COALESCE(l.tx_ref, p.tx_ref) AS transaction_reference,
        l.ledger_entry_id,
        COALESCE(l.provider, p.provider) AS provider,
        l.ledger_timestamp,
        p.provider_timestamp,
        COALESCE(l.currency, p.currency) AS currency,
        l.ledger_amount_cents,
        p.provider_tx_id,
        p.provider_gross_cents,
        p.provider_fee_cents,
        p.provider_net_cents,
        -- Varianza matemática exacta en céntimos
        COALESCE(ABS(l.ledger_amount_cents), 0) - COALESCE(ABS(p.provider_gross_cents), 0) AS gross_variance_cents,
        EPOCH(p.provider_timestamp) - EPOCH(l.ledger_timestamp) AS lag_seconds
    FROM raw_ledger l
    FULL OUTER JOIN all_providers p ON l.tx_ref = p.tx_ref
)
```

### Paso 3: Análisis Temporal Avanzado con Window Functions

El valor analítico real surge al aplicar métricas de ventana sobre el flujo cronológico de liquidaciones:

1. **Running Total de Varianza:** ¿Cómo evoluciona el desfasaje financiero acumulado por divisa (USD, EUR, GBP, ARS) a lo largo del tiempo contable?
2. **Conteo Acumulado de Incidencias:** Mide la tasa de degradación operativa por pasarela en tiempo real.
3. **Ranking de Severidad Relativa:** Identifica de inmediato qué transacciones concentran los desvíos monetarios más críticos dentro de cada divisa.

```sql
windowed_metrics AS (
    SELECT
        transaction_reference,
        provider,
        currency,
        gross_variance_cents,
        ROUND(gross_variance_cents / 100.0, 2) AS gross_variance,
        audit_status,
        -- 1. Varianza acumulada histórica por divisa
        ROUND(
            SUM(gross_variance_cents) OVER (
                PARTITION BY currency
                ORDER BY COALESCE(ledger_timestamp, provider_timestamp)
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
            ) / 100.0, 2
        ) AS running_variance_by_currency,
        -- 2. Conteo acumulado de anomalías por pasarela
        SUM(
            CASE WHEN audit_status != 'EXACT_MATCH' THEN 1 ELSE 0 END
        ) OVER (
            PARTITION BY provider
            ORDER BY COALESCE(ledger_timestamp, provider_timestamp)
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_anomalies_by_provider,
        -- 3. Ranking de impacto financiero relativo dentro de la divisa
        DENSE_RANK() OVER (
            PARTITION BY currency
            ORDER BY ABS(gross_variance_cents) DESC
        ) AS variance_rank_in_currency
    FROM classified_audit
)
```

---

## 5. Validación Contra Ground Truth y Conclusiones

Una de las ventajas clave del enfoque *Engineering-First* aplicado a datos es el **testing automatizado de validación cruzada**.

Al contrastar las clasificaciones automáticas generadas por DuckDB contra la tabla de verdad fundamental ([`reconciliation_ground_truth.parquet`](../data/raw/reconciliation_ground_truth.parquet)), el script [`run_sql_reconciliation.py`](../src/run_sql_reconciliation.py) evalúa métricas de concordancia sobre 1,500 transacciones:

```bash
$ uv run python projects/proj-01-reconciliation/src/run_sql_reconciliation.py
Dataset conciliado exportado exitosamente: projects/proj-01-reconciliation/data/processed/reconciled_movements.parquet
Validación contra Ground Truth: 1500/1500 (100.00% coincidencia)
```

### Lecciones de Arquitectura y Buenas Prácticas

1. **Separación de Responsabilidades (OLTP vs OLAP):**
   La base de datos relacional transaccional (PostgreSQL) debe dedicarse a persistir con rapidez y aislamiento ACID; la conciliación contable multi-fuente debe delegarse a motores analíticos columnares fuera de la ruta crítica de producción.
2. **Formatos de Almacenamiento Modernos:**
   Leer directamente desde archivos Parquet mediante DuckDB elimina la sobrecarga de levantar almacenes de datos costosos para auditorías periódicas, procesando millones de registros en milisegundos en memoria local.
3. **Pensamiento en Conjuntos (OLAP Thinking):**
   Reemplazar bucles procedurales en microservicios por CTEs declarativas y *Window Functions* reduce drásticamente la deuda técnica y permite auditar balances con total transparencia y reproducibilidad.
4. **Precisión Numérica en Fintech:**
   Operar con enteros en céntimos (*Minor Currency Units*) a lo largo de toda la cadena de transformación SQL elimina cualquier riesgo de descuadres fantasma por redondeo de coma flotante.

---

## 6. De PoC a Data Product Product-Grade: FastAPI, Floci y PostgreSQL

El paso definitivo para convertir este motor en un activo empresarial listo para operar 24/7 consistió en su elevación arquitectónica:

* **Validación en Rust con Pydantic v2:** Los contratos de ingesta para webhooks de PayPal y Wise se validan estrictamente en el perímetro de la aplicación mediante DTOs tipados, garantizando que ninguna anomalía sintáctica ingrese al núcleo de dominio.
* **Web Control Plane Unificado (FastAPI):** Exposición de una API RESTful de alto rendimiento (`/api/v1/reconciliation/run`, `/summary`, `/rankings`, `/audit-runs`, `/webhooks/*`) con documentación Swagger/OpenAPI viva en `/docs`.
* **Persistencia Transaccional con Firma Digital SHA-256:** Cada corrida de conciliación se sella criptográficamente mediante hash SHA-256 y se registra en la tabla `audit_runs` de PostgreSQL, contando con fallback transparente a Parquet.
* **Emulación Cloud con Floci & Docker Compose:** Todo el stack está orquestado mediante `compose.yml` e imágenes optimizadas en Alpine Linux (`python:3.11-alpine`, `postgres:16-alpine`), emulando Azure Blob Storage y Key Vault localmente con **Floci** (`floci/floci-az:latest`).
* **Pirámide de Testing Automatizado de 4 Niveles:** Suite de 63 pruebas automáticas (Unitarias, Integración, BDD Gherkin y E2E Subprocess) que certifican la integridad del sistema ante cualquier cambio.

---

*El código fuente reproducible, los generadores sintéticos, el modelo de auditoría en Excel y la configuración de Docker Compose están disponibles en el repositorio:*  
[**`projects/proj-01-reconciliation/`**](../)
