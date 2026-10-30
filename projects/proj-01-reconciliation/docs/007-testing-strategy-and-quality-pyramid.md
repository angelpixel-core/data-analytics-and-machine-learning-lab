# Estrategia de Testing y Pirámide de Calidad de 4 Niveles 🧪

Guía arquitectónica, metodológica y operativa sobre la estrategia de pruebas automatizadas, contratos de datos y documentación viva (*Living Documentation*) en el proyecto de **Conciliación Financiera Multi-Fuente y Detección de Discrepancias** (`proj-01-reconciliation`).

---

## 1. Manifiesto: La Crisis Silenciosa de Calidad en Datos y FinOps

En la ingeniería de software tradicional, un fallo de código suele manifestarse de forma ruidosa e inmediata: excepciones no capturadas (`NullPointerException`, `IndexError`), fallos de compilación, alertas de monitoreo HTTP 500 o caídas completas del servicio.

En la **Ingeniería de Datos y el Análisis Financiero**, los fallos más destructivos son casi siempre **silenciosos**:
1. **Corrupción Silenciosa de Datos (*Silent Data Corruption*):** Registros con valores nulos inesperados, tipos convertidos implícitamente de forma incorrecta, o inconsistencias de redondeo en tipos de coma flotante (`float64`) que no arrojan error pero acumulan centavos o miles de dólares en diferencias contables.
2. **Desplazamiento de Esquema (*Schema Drift*):** Una pasarela de pago (ej. PayPal o Wise) modifica el encabezado de un reporte CSV, invierte la convención de signos de una comisión o introduce un nuevo formato de fecha sin previo aviso.
3. **Desplazamiento Semántico y de Distribución (*Data/Concept Drift*):** Los pipelines procesan registros técnicamente válidos, pero la tasa de transacciones huérfanas se quintuplica debido a fallos intermitentes de red en los webhooks, o las tarifas de pasarela se desvían de las condiciones pactadas por contrato.
4. **Falta de Trazabilidad Regulatoria (*Auditability Gap*):** Los algoritmos de reconciliación actúan como "cajas negras", impidiendo que un auditor financiero o el regulador (SOX, BCBS 239) verifique formalmente la lógica de asignación de partidas pendientes.

Para blindar la integridad del pipeline financiero y garantizar que ningún artefacto defectuoso llegue al Chief Financial Officer (CFO) ni a producción, este proyecto implementa una **Pirámide de Calidad Integral de 4 Niveles** con **BDD (Behavior-Driven Development) como Documentación Viva**.

```
                           ▲
                          / \
                         / E2E \       Nivel 4: Subprocess Black-Box Pipelines
                        /-------\      (bin/transform, bin/monitor, bin/export)
                       /   BDD   \     Nivel 3: Acceptance & Living Documentation
                      /-----------\    (4 Features Gherkin: Negocio, SLA, Excel)
                     / Integration \   Nivel 2: Storage & Query Engines
                    /---------------\  (DuckDB SQL, Parquet, OpenPyXL, Webhooks)
                   /   Unit Tests    \ Nivel 1: Domain Models & Value Objects
                  /-------------------\ (Money, Minor Units, Math Invariants, SLA)
```

---

## 2. Testing Tradicional de Software vs. Data Analytics & ML Testing

El testing en la industria de analítica de datos difiere estructuralmente del testing en desarrollo web o microservicios estándar:

| Dimensión | Software Tradicional (CRUD / Web Apps) | Data Analytics & Pipelines Financieros | Machine Learning & FinOps |
| :--- | :--- | :--- | :--- |
| **Objeto Primario de Prueba** | Lógica de código y algoritmos deterministas. | Relación simbiótica entre **Código**, **Datos** y **Esquemas**. | Comportamiento estadístico, distribuciones y umbrales tolerables. |
| **Naturaleza del Fallo** | Crash, error de sintaxis, código de estado HTTP 5xx. | Pipeline termina con éxito (exit code 0), pero los datos de salida son erróneos. | Degradación gradual de métricas, anomalías no detectadas o falsos positivos. |
| **Determinismo** | Casi 100% determinista mediante mocks e inyección de dependencias. | Vulnerable a variabilidad en volúmenes, latencias externas y cardinalidad de datos. | Estocástico: requiere semillas PRNG (`SEED=42`) para garantizar reproducibilidad exacta. |
| **Manejo de Moneda** | Frecuentemente ignorado o delegado a librerías de UI. | **Mandatario:** Moneda minoritaria (céntimos enteros `int64`) para erradicar errores de coma flotante. | Auditoría de varianzas absolutas y relativas por ventana temporal. |
| **Contratos** | OpenAPI / Swagger, gRPC Proto, interfaces de tipos. | **Data Contracts:** Esquemas Parquet estrictos, no nulidad, unicidad y reglas de integridad referencial. | SLAs FinOps: tasa STP, desviación de comisiones, tasa de huérfanos. |
| **Documentación** | Wikis, comentarios de código o docs autogenerados. | Documentos que se desactualizan rápidamente frente a cambios en SQL. | **Living Documentation (Gherkin):** El archivo `.feature` es al mismo tiempo la especificación de negocio y el test ejecutable. |

### La técnica de "Golden Datasets" y Determinismo Financiero

En entornos de testing analítico, los mocks tradicionales basados en funciones vacías o retornos estáticos suelen ser insuficientes porque enmascaran errores de joins relacionales y agregaciones SQL complejas.

Este proyecto utiliza el patrón **Golden Dataset Sintético y Determinista**:
- El generador [`src/reconciliation/reconciliation_engine/infrastructure/generators/synthetic_data_generator.py`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/src/reconciliation/reconciliation_engine/infrastructure/generators/synthetic_data_generator.py) crea conjuntos de datos reproducibles bit a bit controlados por una semilla (`SEED=42`).
- El generador produce intencionalmente el archivo `ground_truth.parquet`, el cual contiene la verdad de referencia precomputada de cada transacción y su anomalía inyectada.
- Los tests de integración y aceptación cruzan los resultados producidos por el motor de conciliación DuckDB contra el *Ground Truth*, exigiendo un **100.0% de precisión y exhaustividad contable**.

---

## 3. Benchmark de Herramientas de Calidad en la Industria de Datos

Existen múltiples herramientas en el ecosistema moderno de datos. A continuación se presenta una comparativa técnica entre los estándares del mercado y la arquitectura adoptada en este laboratorio:

| Herramienta | Enfoque Principal | Puntos Fuertes | Limitaciones para Micro-Pipelines y DX Local |
| :--- | :--- | :--- | :--- |
| **Great Expectations (GX)** | Pruebas de expectativa sobre DataFrames / SQL. | Riquísimo catálogo de expectativas declarativas (`expect_column_values_to_not_be_null`), generación de Data Docs en HTML. | Complejidad de configuración (Contexts, Data Sources, Checkpoints), dependencias pesadas, curva de aprendizaje empinada y fricción en CI/CD rápido. |
| **dbt Tests / Elementary** | Pruebas sobre Data Warehouses (Snowflake, BigQuery). | Nativo para analistas SQL, pruebas singulares y genéricas en YAML, alertas a Slack integradas. | Fuerte acoplamiento al ecosistema dbt, requiere un almacén SQL externo o adaptador, no apto para utilidades CLI locales o modelos Excel dinámicos. |
| **Soda Core (SodaCL)** | Lenguaje declarativo de aserciones de calidad. | Sintaxis amigable en YAML, soporte multiconector, desacoplado de frameworks específicos. | Orientado a auditorías periódicas, modelo comercial freemium empujando Soda Cloud SaaS, integración BDD limitada. |
| **AWS Deequ (Amazon)** | Pruebas de calidad a escala masiva sobre Apache Spark. | Excelente para Petabytes de datos, métricas estadísticas distribuidas y detección de anomalías. | Requiere entorno JVM y clúster Spark; inviable y desmesurado para aplicaciones de analítica ágil o microservicios ligeros. |
| **Evidently AI / Deepchecks** | Monitoreo de Data Drift y calidad de modelos ML. | Dashboards interactivos de distribución estadística, pruebas de deriva multivariable. | Especializado en ML post-entrenamiento; carece de primitivas para conciliación contable de doble partida o auditoría de comisiones pasarela. |
| **Nuestra Elección: DuckDB + Pytest-BDD + OpenPyXL + Rich** | **Arquitectura de Calidad Embebida, Ultraligera y Expresiva.** | **100% Portátil y Rápida:** Ejecuta toda la suite en < 4 segundos. Contratos BDD legibles para negocio y auditores, motor SQL vectorizado en memoria sin dependencias externas, reporter Rich para terminales CI/CD. | Diseñado para microservicios analíticos de alto rendimiento y pipelines locales/monorepo. |

---

## 4. Especificación de la Pirámide de Calidad de 4 Niveles

La suite de pruebas del proyecto está físicamente organizada bajo [`projects/proj-01-reconciliation/tests/`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/tests/):

```
projects/proj-01-reconciliation/tests/
├── __init__.py
├── conftest.py                       # Hook pytest_terminal_summary con Rich Console Report
├── unit/                             # NIVEL 1: Pruebas unitarias puras y aisladas
│   ├── __init__.py
│   ├── test_domain_money.py          # Objeto de Valor Money, invariantes y aritmética de céntimos
│   ├── test_finops_guardrails_unit.py # Umbrales de SLA, parsing de YAML y severidades
│   └── test_reconciliation_smoke.py # Arquitectura hexagonal y consistencia de módulos
├── integration/                      # NIVEL 2: Integración de motores de cómputo y almacenamiento
│   ├── __init__.py
│   ├── test_sql_reconciliation.py    # Motor DuckDB SQL, esquemas de tablas y Ground Truth
│   ├── test_excel_audit.py           # Generador OpenPyXL, fórmulas vivas y 5 hojas de auditoría
│   └── test_finops_guardrails_integration.py # Pipeline de incidentes y exportación JSON
├── acceptance/                       # NIVEL 3: Aceptación y Living Documentation (BDD Gherkin)
│   ├── __init__.py
│   ├── features/
│   │   ├── 01_multi_provider_ingestion_and_normalization.feature
│   │   ├── 02_anomaly_detection_rules.feature
│   │   ├── 03_finops_sla_guardrails.feature
│   │   └── 04_excel_audit_reporting.feature
│   └── test_acceptance_specs.py      # Step definitions de pytest-bdd para los 4 features
└── e2e/                              # NIVEL 4: Pruebas End-to-End de caja negra por subproceso
    ├── __init__.py
    └── test_cli_pipeline_e2e.py      # Invocación real de ejecutables CLI en bin/ contra tmp_path
```

### 4.1 Nivel 1: Pruebas Unitarias (`tests/unit/`, `@pytest.mark.unit`)
- **Objetivo:** Verificar la lógica pura de dominio sin acceso al sistema de archivos, bases de datos o red.
- **Componentes Evaluados:**
  - `Money`: Invariantes de signos, conversión a representación decimal `to_decimal()`, suma/resta protegida contra mezclas de divisas (`CurrencyMismatchError`).
  - `FinOpsThresholds`: Carga declarativa desde `finops_thresholds.yaml`, valores por defecto defensivos.
  - Servicios de Dominio: Clasificación de estados contables (`classify_audit_movement`).
- **Tiempo de ejecución:** < 0.2 segundos.

### 4.2 Nivel 2: Pruebas de Integración (`tests/integration/`, `@pytest.mark.integration`)
- **Objetivo:** Verificar la correcta interacción entre adaptadores secundarios, motores analíticos y formatos de archivo físicos.
- **Componentes Evaluados:**
  - `DuckDBReconciliationEngine`: Ejecución del script relacional `reconcile_movements.sql`, validación de tipos Parquet y cálculo de varianzas contra `ground_truth.parquet`.
  - `OpenPyXLAuditReportAdapter`: Generación del libro institucional `Fintech_Reconciliation_Audit_Model.xlsx`, verificación de las 5 hojas (`Executive Summary`, `Discrepancies`, `Ledger Reconciliation`, `Gateway Logs`, `Audit Trail`), y validación de fórmulas vivas (`=COUNTA`, `=B5-C5`, `=SUMIF`).
  - `EvaluateFinOpsGuardrailsHandler`: Evaluación end-to-end de salud operativa de lotes y exportación de payload de alerta JSON.
- **Tiempo de ejecución:** ~1.4 segundos.

### 4.3 Nivel 3: Pruebas de Aceptación y BDD Living Documentation (`tests/acceptance/`, `@pytest.mark.bdd`)
- **Objetivo:** Validar que los casos de uso cumplan estrictamente con las reglas de negocio y proveer especificaciones auditables en lenguaje natural estructurado (Gherkin).
- **Los 4 Features Canónicos:**
  1. [`01_multi_provider_ingestion_and_normalization.feature`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/tests/acceptance/features/01_multi_provider_ingestion_and_normalization.feature): Normalización de reportes heterogéneos (PayPal con comisiones negativas vs. Wise con columnas separadas de fees) a céntimos enteros.
  2. [`02_anomaly_detection_rules.feature`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/tests/acceptance/features/02_anomaly_detection_rules.feature): Determinación exacta de los 7 estados de auditoría (`EXACT_MATCH`, `FX_SLIPPAGE`, `FEE_DRIFT`, `SETTLEMENT_LAG`, `ORPHAN_LEDGER`, `ORPHAN_PROVIDER`, `MULTI_ANOMALY`) y asignación de la acción requerida.
  3. [`03_finops_sla_guardrails.feature`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/tests/acceptance/features/03_finops_sla_guardrails.feature): Disparo de umbrales SLA (Tasa STP, Varianza Neta, Picos de Huérfanos, Deriva de Comisiones), clasificación de severidad (`PASSED`, `WARNING`, `FAILED`) y despacho de webhooks multicanal (Slack, Teams, WhatsApp).
  4. [`04_excel_audit_reporting.feature`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/tests/acceptance/features/04_excel_audit_reporting.feature): Verificación de fórmulas vivas y formato condicional contable sin valores estáticos en las celdas calculadas.
- **Tiempo de ejecución:** ~0.8 segundos.

### 4.4 Nivel 4: Pruebas End-to-End por Subproceso (`tests/e2e/`, `@pytest.mark.e2e`)
- **Objetivo:** Ejecutar la suite de forma externa de "caja negra" tal y como lo haría un orquestador (Airflow, Dagster), un pipeline de CI/CD (GitHub Actions) o un operador de terminal.
- **Mecanismo:** Utiliza `subprocess.run` para invocar los binarios reales ubicados en [`projects/proj-01-reconciliation/bin/`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/bin/) contra un directorio aislado de pruebas (`tmp_path`).
- **Escenarios Verificados:**
  1. `test_cli_master_help_and_subcommands`: Verificación de `bin/reconcile-cli --help` y todos sus subcomandos registrados.
  2. `test_cli_summary_and_ranking_queries`: Ejecución de consultas analíticas ad-hoc (`summary` y `ranking`).
  3. `test_e2e_reconciliation_pipeline_flow`: Ejecución de `bin/transform --clean --validate`.
  4. `test_e2e_finops_monitor_and_fail_on_warning_gate`: Validación del Quality Gate operativo: `bin/monitor` retorna código 0 bajo advertencias tolerables, pero bloquea el pipeline con código de error 1 al invocar `--fail-on-warning`.
  5. `test_e2e_export_excel_and_deliverables`: Generación física de entregables institucionales (`bin/export --format excel`).
- **Tiempo de ejecución:** ~3.9 segundos.

---

## 5. BDD como Living Documentation y Auditoría Financiera

Una de las principales ventajas de usar `pytest-bdd` y Gherkin en este laboratorio es su capacidad de servir como **Living Documentation** (Documentación Viva).

### Ejemplo de Escenario Real de Auditoría:
```gherkin
  Scenario Outline: Deterministic audit status classification and action assignment
    Given a ledger transaction "<tx_id>" of amount <ledger_amount_cents> and direction "<direction>"
    And an associated provider record from "<provider>" with gross <provider_gross_cents> and fee <provider_fee_cents>
    And a settlement delay of <delay_hours> hours
    When the reconciliation engine evaluates the transaction match
    Then the audit status must be classified as "<expected_status>"
    And the recommended operational action must be "<expected_action>"

    Examples:
      | tx_id        | ledger_amount_cents | direction | provider | provider_gross_cents | provider_fee_cents | delay_hours | expected_status   | expected_action              |
      | TX-MATCH-01  | 10000               | CREDIT    | PAYPAL   | 10000                | -300               | 0.05        | EXACT_MATCH       | None - Settled               |
      | TX-SLIP-01   | 50000               | CREDIT    | PAYPAL   | 48500                | -1500              | 0.10        | FX_SLIPPAGE       | Check FX conversion rate     |
      | TX-FEE-01    | 20000               | CREDIT    | WISE     | 20000                | -2500              | 0.50        | FEE_DRIFT         | Review gateway fee tier      |
      | TX-LAG-01    | 15000               | CREDIT    | PAYPAL   | 15000                | -450               | 48.00       | SETTLEMENT_LAG    | Monitor settlement delay     |
      | TX-ORPH-01   | 30000               | CREDIT    | NONE     | 0                    | 0                  | 0.00        | ORPHAN_LEDGER     | Investigate missing webhook  |
      | TX-ORPH-02   | 0                   | NONE      | WISE     | 18500                | -370               | 0.20        | ORPHAN_PROVIDER   | Imputar Saldo No Identificado|
```

### Valor para Auditoría Externa y Reguladores:
1. **Comprensión sin Código:** Los auditores no técnicos pueden leer directamente la tabla de ejemplos y verificar que las políticas de conciliación cumplan con las directrices contables de la empresa.
2. **Imposibilidad de Divergencia:** Si la lógica del motor SQL en DuckDB cambia sin actualizar la especificación BDD, la suite de pruebas falla en el pipeline de CI/CD. La documentación y el código están matemáticamente sincronizados.

---

## 6. Comandos Operativos y Quality Gates

El desarrollador y los agentes de integración continua disponen de targets canónicos de Makefile para interactuar con la pirámide:

### Comandos Rápidos por Capa
| Objetivo | Comando Makefile (Raíz) | Comando Pytest Equivalente |
| :--- | :--- | :--- |
| **Pirámide Completa** | `make stack/test` | `uv run pytest -v` |
| **Nivel 1: Unitario** | `make stack/test/unit` | `uv run pytest -m unit -v` |
| **Nivel 2: Integración** | `make stack/test/integration` | `uv run pytest -m integration -v` |
| **Nivel 3: Aceptación BDD** | `make stack/test/acceptance` | `uv run pytest -m bdd -v` |
| **Nivel 4: E2E CLI** | `make stack/test/e2e` | `uv run pytest -m e2e -v` |

### Puertas de Calidad Estática y Dinámica (`stack/check`)
Para validar el código antes de cada commit o pull request:
```bash
# Ejecutar verificación completa: Ruff linter + Ruff formatter + Pirámide de pruebas (40 tests)
make stack/check

# Ejecutar únicamente una capa específica mediante el parámetro SCOPE
make stack/check SCOPE=lint
make stack/check SCOPE=format
make stack/check SCOPE=unit
make stack/check SCOPE=integration
make stack/check SCOPE=acceptance
make stack/check SCOPE=e2e
```

### Reporte Ejecutivo en Terminal con Rich
Al finalizar la ejecución de las pruebas, el hook `pytest_terminal_summary` configurado en [`projects/proj-01-reconciliation/tests/conftest.py`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/tests/conftest.py) genera un panel ejecutivo de salud operativa en la consola:

```text
    Fintech Reconciliation Lab — 4-Tier Test Pyramid & BDD Executive Health     
╭──────────────────────────────────────┬──────────────────┬──────────┬──────────────┬────────╮
│ Capa / Nivel de Testing              │ Marker           │ Tests    │ Tiempo (s)   │ Salud  │
├──────────────────────────────────────┼──────────────────┼──────────┼──────────────┼────────┤
│ Unit Tests (Domain Models & Pure)    │ @pytest.mark.unit│ 13       │ 0.12s        │ 100% OK│
│ Integration Tests (DuckDB & OpenPyXL)│ @pytest.mark.int │ 4        │ 1.40s        │ 100% OK│
│ Acceptance Tests (BDD Living Docs)   │ @pytest.mark.bdd │ 18       │ 0.75s        │ 100% OK│
│ End-to-End Tests (Subprocess CLI)    │ @pytest.mark.e2e │ 5        │ 3.99s        │ 100% OK│
├──────────────────────────────────────┼──────────────────┼──────────┼──────────────┼────────┤
│ TOTAL SUITE ACROSS 4 TIERS           │ --               │ 40       │ 6.26s        │ EXCEL. │
╰──────────────────────────────────────┴──────────────────┴──────────┴──────────────┴────────╯
╭─────────── Living Documentation — 4 BDD Gherkin Features Verified ───────────╮
│ ✔ 01_multi_provider_ingestion_and_normalization.feature                      │
│ ✔ 02_anomaly_detection_rules.feature                                         │
│ ✔ 03_finops_sla_guardrails.feature                                           │
│ ✔ 04_excel_audit_reporting.feature                                           │
╰──────────────────────────────────────────────────────────────────────────────╯
```

---

## 7. Conclusión y Buenas Prácticas para el Monorepo

1. **Aislamiento de Pruebas Unitarias:** Ninguna prueba unitaria debe importar DuckDB ni tocar el disco. Mantenerlas < 0.2s garantiza ciclos de feedback inmediatos durante el desarrollo.
2. **Cero Cálculos con Floats:** Cualquier aserción que involucre dinero debe expresarse en céntimos (`int`) o usando el objeto de valor `Money`.
3. **Black-box para E2E:** Los tests E2E deben invocar los scripts de `bin/` usando `subprocess`, garantizando que las interfaces CLI, variables de entorno y códigos de salida se comporten idénticamente en producción.
4. **BDD como Contrato Vinculante:** Cualquier cambio en las reglas de auditoría financiera debe comenzar con la actualización de los archivos `.feature`, asegurando la trazabilidad del requerimiento de negocio a la implementación técnica.

