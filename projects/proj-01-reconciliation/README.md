# Proyecto 01: Conciliación Financiera y Detección de Discrepancias

**Dominio:** Fintech & Cross-border Payments  
**Contexto de Referencia:** Nubi (*PayPal, Wise, adquirentes locales*)  
**Stack Principal:** DuckDB, SQL (OLAP Window Functions), Python (Polars), Marimo, Altair, Pytest-BDD, Excel Avanzado  

> 🚀 **¿Quieres clonar, ejecutar y auditar este proyecto paso a paso?**  
> Consulta la [**Guía Completa de Ejecución (Walkthrough / Golden Path en 14 Pasos)**](docs/001-walkthrough.md) para un recorrido reproducible e idempotente de punta a punta con capturas reales embebidas para cada instrucción.

---

## 🎯 Objetivo de Negocio

Construir un motor de conciliación automatizado para parear transacciones multi-fuente heterogéneas contra el libro mayor contable (*Core Ledger*), detectando y categorizando automáticamente:
1. **Comisiones implícitas / discrepancias de fees (`FEE_DRIFT`):** Diferencias entre el monto esperado y el liquidado por el proveedor que superan el tier contractual del 5.0%.
2. **Fluctuación cambiaria (`FX_SLIPPAGE`):** Diferencias en el tipo de cambio aplicado en transacciones cross-border vs tipo de cambio de referencia.
3. **Desfases temporales (`SETTLEMENT_LAG`):** Operaciones registradas en el ledger cuya confirmación bancaria ocurre con 24-72h de retraso.
4. **Fantasmas y duplicados (`ORPHAN_LEDGER` / `ORPHAN_PROVIDER`):** Transacciones presentes en extractos de pasarelas sin asiento contable correspondiente y viceversa.

---

## 🧠 Prerrequisitos Técnicos y de Dominio

Para comprender e interactuar a fondo con este proyecto, se recomienda familiaridad con:

* **Python 3.11+ & Gestor `uv`:** Uso de entornos virtuales aislados, lockfiles reproducibles y tipado estático con Data Classes.
* **SQL Analítico (OLAP):** Comprensión profunda de Common Table Expressions (CTEs), uniones externas bi-direccionales (`FULL OUTER JOIN`) y *Window Functions* (`SUM() OVER (PARTITION BY ... ORDER BY ...)`, `DENSE_RANK()`).
* **Ingeniería de Datos en FinTech:** Modelado en *Minor Currency Units* (importes en céntimos enteros `amount_cents: BIGINT` para erradicar errores de redondeo de coma flotante IEEE 754).
* **DuckDB & Marimo:** Ejecución de consultas analíticas vectorizadas in-process sobre archivos Parquet particionados y notebooks reactivos basados en DAG con gráficos declarativos en **Altair**.
* **Auditoría Financiera en Excel & BDD:** Fórmulas dinámicas (`COUNTA`, `COUNTIF`, `SUMIF`, `IF` multicondicional anidado), formato condicional semafórico y especificaciones ejecutables en Gherkin (`pytest-bdd`).

---

## 📦 Entregables del Data Product

- [x] **Arquitectura Clean / Hexagonal (`src/reconciliation/`) + CLI Unificada (`Typer` + `bin/`) + `Makefile` DX Agnóstico:** Separación estricta en 4 capas (`domain`, `application`, `infrastructure`, `interfaces/cli`), inyección de dependencias (`ReconciliationContainer`), entrypoints ejecutables en `bin/` y contrato `make stack/{stage}`.
- [x] **Generador de Datos Sintéticos Idempotente:** Generador determinista reproducible con Minor Currency Units (céntimos enteros), auto-limpieza de ciclos previos y tabla de auditoría Ground Truth (`GenerateSyntheticDataCommand` / `SyntheticDataGeneratorAdapter` / `shared/generators/reconciliation_generator.py`).
- [x] **SQL Reconciliation Engine:** Modelos analíticos (CTEs y Window Functions) implementados sobre DuckDB con 100% de coincidencia exacta vs Ground Truth (`sql/reconcile_movements.sql`, `RunReconciliationCommand`, `DuckDBAdapter`).
- [x] **Excel Audit Model:** Modelo interactivo con `COUNTA`, `COUNTIF`, `SUMIF`, `IF` anidado, tarjetas KPI y reglas de formato condicional de auditoría (`ExportExcelAuditCommand`, `OpenPyXLAuditExporterAdapter`, `deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx`).
- [x] **Interactive RCA Dashboard (Marimo + DuckDB + Altair):** Aplicación reactiva para Análisis de Causa Raíz con filtros "What-If", 6 tarjetas KPI, 4 módulos gráficos y exportación estática autocontenida (`notebooks/reconciliation_rca.py`, `deliverables/showcase/rca_dashboard.html`).
- [x] **FinOps Threshold Monitoring & Alerting Guardrails:** Motor de evaluación de SLAs financieros (`EvaluateFinOpsGuardrailsCommand`, `config/finops_thresholds.json`) con reporte semafórico `RichConsoleAdapter` y despacho de payloads JSON vía `MultiChannelWebhookAdapter` para **Slack Block Kit**, **Microsoft Teams Adaptive Cards** y **WhatsApp Cloud API** (`data/processed/latest_alert_payload.json`).
- [x] **Pirámide de Testing Automatizado & Especificación Viva BDD:** 18 pruebas automatizadas (`unit`, `integration`, `bdd`) con escenarios Gherkin en español y reportero visual Rich (`tests/features/anomaly_detection_rules.feature`, `tests/test_bdd_anomalies.py`, `tests/test_finops_guardrails.py`, `tests/conftest.py`).
- [x] **Deliverables & Content Engine:**
  - [x] `deliverables/article.md`: Post técnico pilar de arquitectura de conciliación financiera (CMS-ready).
  - [x] `deliverables/showcase/`: Libro interactivo de auditoría en Excel (`Fintech_Reconciliation_Audit_Model.xlsx`), aplicación estática de causa raíz (`rca_dashboard.html`) y resumen técnico para CMS (`portfolio-showcase.md`).
  - [x] `deliverables/social-drafts/`: Lecciones aprendidas, carruseles, video scripts y prompts visuales (LinkedIn, X, TikTok).
- [x] **Documentación Técnica & Auditoría:**
  - [x] `docs/README.md`: Índice centralizado y orden de lectura de la documentación.
  - [x] `docs/001-walkthrough.md`: Guía de ejecución paso a paso (Golden Path en 14 Pasos) con comandos y 22 capturas de evidencia reales.
  - [x] `docs/002-excel-audit-guide.md`: Manual de interfaz de auditoría, signos contables y diccionario de columnas A–M.
  - [x] `docs/003-cfo-business-questions-and-insights.md`: Preguntas estratégicas del CFO, cuantificación de capital en riesgo y matriz de SLAs.
  - [x] `docs/004-rca-dashboard-usage-guide.md`: Guía operativa bloque a bloque del dashboard interactivo de Análisis de Causa Raíz en Marimo.
  - [x] `docs/005-finops-incident-response-and-guardrails.md`: Protocolo de escalamiento y monitoreo continuo de umbrales FinOps.
  - [x] `docs/006-hexagonal-architecture-cli-and-dx-guide.md`: Especificación de las 4 capas Clean/Hexagonal, CLI (`Typer` + `bin/`) y `Makefile` agnóstico.

---

## 💻 Cómo Probar y Explorar Interactivamente el Proyecto

El proyecto ofrece un contrato **Developer Experience (DX)** agnóstico de la tecnología mediante `make stack/{stage}` (que invoca internamente los ejecutables de `projects/proj-01-reconciliation/bin/`), permitiendo además correr todo el Golden Path con un solo comando (`make stack/golden-path`):

> ⚠️ **Nota sobre Aliases de Retrocompatibilidad (`BACKWARD-COMPATIBILITY-ALIAS`):** Los targets `make stack/sync`, `make stack/generate`, `make stack/reconcile`, `make stack/excel`, `make stack/rca`, `make stack/guardrails` y `make stack/test` se mantienen disponibles únicamente por **compatibilidad hacia atrás** y están explícitamente etiquetados en el `Makefile` para futura depreciación/remoción. Se recomienda usar siempre los **targets canónicos agnósticos** mostrados a continuación.

### 0. (Opcional) Sincronización de Entorno y Limpieza de Artefactos de Ciclos Previos
```bash
# Sincronizar dependencias uv y activar .githooks (Alias legacy: make stack/sync)
make stack/setup

# Limpiar todos los artefactos generados (sub-targets disponibles: stack/clean/raw, stack/clean/processed, stack/clean/deliverables)
make stack/clean
```

### 1. Re-generación de Datasets Sintéticos (1,500 transacciones)
```bash
# Comando canónico agnóstico (Alias legacy: make stack/generate)
make stack/ingest SEED=42 TXS=1500

# O invocando directamente el entrypoint CLI de bin/:
uv run python projects/proj-01-reconciliation/bin/ingest --seed 42 --transactions 1500
```

### 2. Ejecución del Pipeline Analítico DuckDB y Validación vs Ground Truth
```bash
# Comando canónico agnóstico (Alias legacy: make stack/reconcile)
make stack/transform
# Salida esperada: Validación contra Ground Truth: 1500/1500 (100.00% coincidencia)

# O invocando directamente el entrypoint CLI de bin/:
uv run python projects/proj-01-reconciliation/bin/transform
```

### 3. Consultas Ad-Hoc Interactivas desde Terminal (CLI / DuckDB)
Puedes consultar el resumen analítico por estado directamente desde el sub-target o el comando `summary` de la CLI:
```bash
# Sub-target agnóstico de resumen ejecutivo:
make stack/transform/summary

# O consulta SQL ad-hoc directa sobre el archivo Parquet:
uv run python -c "
import duckdb
duckdb.sql('''
SELECT
    audit_status,
    COUNT(*) AS total_transacciones,
    ROUND(SUM(gross_variance_cents)/100.0, 2) AS varianza_usd
FROM read_parquet('projects/proj-01-reconciliation/data/processed/reconciled_movements.parquet')
GROUP BY audit_status
ORDER BY total_transacciones DESC
''').show()
"
```

> ℹ️ El paquete Python `duckdb` no incluye el ejecutable CLI, por eso se usa el módulo vía `uv run python -c` o `make stack/transform/summary`. Si prefieres el shell interactivo, instala el CLI aparte (`brew install duckdb`).

### 4. Generación y Apertura del Modelo de Auditoría en Excel Interactivo
```bash
# Exportar únicamente el modelo Excel (Alias legacy: make stack/excel)
make stack/export/excel SAMPLE_SIZE=100
open projects/proj-01-reconciliation/deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx
```
> 📘 Consulta la [Guía del Modelo de Auditoría en Excel](docs/002-excel-audit-guide.md) y [Preguntas de Negocio del CFO](docs/003-cfo-business-questions-and-insights.md) para conocer en detalle las convenciones contables, fórmulas vivas y diccionario de columnas A–M.

### 5. Dashboard Interactivo de Análisis de Causa Raíz (Marimo) y Exportación HTML
```bash
# Ejecutar el dashboard interactivo en vivo en http://localhost:2718 (Alias legacy: make stack/rca)
make stack/serve PORT=2718

# Exportar como reporte HTML estático autocontenido (o usar 'make stack/export' para Excel + HTML)
make stack/export/html

open projects/proj-01-reconciliation/deliverables/showcase/rca_dashboard.html
```

**Evidencia Visual (`http://localhost:2718/` — Edición Reactiva de Bloques y Tarjetas KPI):**

![Edición interactiva en Marimo http://localhost:2718 y tarjetas KPI del RCA Dashboard](docs/assets/rca-blocks/block-03-sql-and-kpi-cards.png)

> 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** En la mitad superior observamos la celda viva de código en `http://localhost:2718/` donde el motor **DuckDB** aplica en milisegundos los filtros del usuario sobre el archivo Parquet conciliado; inmediatamente debajo se renderizan las **6 tarjetas de signos vitales de Tesorería**: de las **1,500 transacciones** auditadas, el **70.47% (`1,057` pagos)** se conciliaron automáticamente sin intervención humana (*STP Rate*), mientras que existen **443 discrepancias** que generan un descuadre neto de **$3,591.44 USD** (con una exposición máxima individual de **$3,495.55 USD** y una demora mediana de liquidación de **0.4 horas**).

**Evidencia Visual (4 Módulos Diagnósticos de Causa Raíz en `rca_dashboard.html`):**

![Módulos diagnósticos del RCA Dashboard: FX Slippage, Fee Drift, Settlement Lag y Huérfanos](docs/assets/walkthrough/step-10b-rca-charts-showcase.png)

> 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Esta vista consolida los **4 módulos visuales de investigación forense** del reporte exportado (`rca_dashboard.html`): **(1) FX Slippage** aislando la pérdida cambiaria de **$360.21 USD** en `111` operaciones cross-border; **(2) Fee Drift** marcando con una línea roja el límite contractual del **5.0%** violado en `119` cobros por recargos ocultos de pasarela; **(3) Settlement Lag** evidenciando las `142` operaciones retenidas más de 24h por corte bancario o fin de semana; y **(4) Diagnóstico de Huérfanos** separando los **$9,424.98 USD** en cobros pendientes de liquidar (`ORPHAN_LEDGER`) frente a los **-$6,193.75 USD** cobrados sin asiento interno (`ORPHAN_PROVIDER`).

> 📘 Consulta la [**Guía de Uso del Dashboard RCA Interactivo (Desglose Bloque a Bloque en `http://localhost:2718/`)**](docs/004-rca-dashboard-usage-guide.md) para revisar la especificación técnica, la captura individual y la interpretación de negocio de cada uno de los **8 bloques** que componen `notebooks/reconciliation_rca.py`.

### 6. Monitoreo FinOps de Umbrales y Despacho de Alertas (SLA Guardrails)
```bash
# Evalúa los 4 SLA Gates y exporta el payload Slack/Teams/WhatsApp (Alias legacy: make stack/guardrails)
make stack/monitor STRICT=false
```
> 📘 Consulta la [Guía de Monitoreo FinOps y Respuesta a Incidentes](docs/005-finops-incident-response-and-guardrails.md) para el runbook de escalamiento por severidad (`INFO`, `WARNING`, `CRITICAL`).

### 7. Ejecución del Quality Gate y Pirámide de Pruebas (Unit + Integration + BDD)
```bash
# Ejecutar únicamente los escenarios ejecutables BDD (Gherkin)
make stack/check/bdd

# Ejecutar la suite completa de 18 tests con reporte visual Rich (Alias legacy: make stack/test)
make stack/check/test

# Ejecutar el Quality Gate completo (Ruff Linter + Ruff Formatter + Pytest)
make stack/check
```

---

## 📂 Estructura del Proyecto (Clean / Hexagonal Architecture)

```text
proj-01-reconciliation/
├── Makefile                                       # Implementación encapsulada de targets make stack/...
├── bin/                                           # Entrypoints ejecutables de línea de comandos
│   ├── reconcile-cli                              # CLI unificada Typer (ingest, reconcile, summary, export-*, serve-rca, guardrails)
│   ├── ingest                                     # Wrapper ejecutable para ingesta sintética
│   ├── transform                                  # Wrapper ejecutable para conciliación SQL DuckDB
│   ├── export                                     # Wrapper ejecutable para exportación Excel y HTML
│   ├── serve                                      # Wrapper ejecutable para servidor interactivo Marimo (:2718)
│   └── monitor                                    # Wrapper ejecutable para evaluación FinOps SLA Guardrails
├── config/
│   └── finops_thresholds.json                     # Umbrales contractuales de los 4 SLA Gates FinOps
├── docs/
│   ├── README.md                                  # Índice central y orden de lectura de documentación
│   ├── 001-walkthrough.md                         # Guía de ejecución paso a paso (Golden Path en 14 Pasos)
│   ├── 002-excel-audit-guide.md                   # Manual de interfaz contable, signos y columnas Excel
│   ├── 003-cfo-business-questions-and-insights.md # Preguntas estratégicas e insights para el CFO
│   ├── 004-rca-dashboard-usage-guide.md           # Guía bloque a bloque del dashboard RCA (http://localhost:2718)
│   ├── 005-finops-incident-response-and-guardrails.md # Runbook de monitoreo FinOps y alertas SLA
│   ├── 006-hexagonal-architecture-cli-and-dx-guide.md # Especificación Clean/Hexagonal, CLI y Makefile
│   └── assets/
│       ├── rca-blocks/                            # 8 capturas bloque a bloque del editor Marimo (localhost:2718)
│       └── walkthrough/                           # 22 capturas reales de evidencia (step-01 a step-14)
├── src/
│   └── reconciliation/                            # Paquete Clean / Hexagonal Architecture
│       ├── domain/                                # Anillo 1: Value Objects (Money), Entidades, Eventos y Servicios puros
│       ├── application/                           # Anillo 2: Commands, Queries y Ports (Interfaces/Protocols)
│       ├── infrastructure/                        # Anillo 3: Adaptadores (DuckDB, Parquet, OpenPyXL, Webhooks, Rich)
│       └── interfaces/cli/                        # Anillo 4: CLI Typer (app.py) e Inyección de Dependencias (container.py)
├── sql/
│   └── reconcile_movements.sql                    # Pipeline analítico OLAP (CTEs + Window Functions)
├── notebooks/
│   └── reconciliation_rca.py                      # Dashboard reactivo RCA (Marimo + DuckDB + Altair)
├── tests/
│   ├── conftest.py                                # Fixtures compartidos y reportero visual Rich
│   ├── features/
│   │   └── anomaly_detection_rules.feature        # Especificación ejecutable Gherkin en español
│   ├── test_bdd_anomalies.py                      # Step definitions BDD contra servicios de dominio
│   ├── test_excel_audit.py                        # Validación de fórmulas vivas y celdas KPI
│   ├── test_finops_guardrails.py                  # Pruebas unitarias e integración de SLA Guardrails
│   ├── test_reconciliation_smoke.py               # Validación de estructura hexagonal y Value Objects
│   └── test_sql_reconciliation.py                 # Test de precisión (100% vs Ground Truth) y Queries
├── data/
│   ├── raw/                                       # Extractos sintéticos CSV/Parquet y Ground Truth
│   └── processed/                                 # Dataset conciliado (reconciled_movements.parquet)
└── deliverables/
    ├── article.md                                 # Artículo técnico pilar (~9 min) para CMS
    ├── showcase/
    │   ├── Fintech_Reconciliation_Audit_Model.xlsx # Modelo de auditoría en Excel descargable
    │   ├── portfolio-showcase.md                  # Ficha técnica y métricas para CMS
    │   └── rca_dashboard.html                     # Reporte interactivo estático del Dashboard RCA
    └── social-drafts/                             # Micro-contenido listo para publicar
        ├── 01-linkedin/                           # Post + Visual Assets (GIF/JPG/prompt.md)
        ├── 02-x-carousel/                         # Hilo de X + Slides + Visual Assets (GIF/JPG/prompt.md)
        └── 03-short-video/                        # Script de video 50s + Visual Assets (prompt.md)
```
