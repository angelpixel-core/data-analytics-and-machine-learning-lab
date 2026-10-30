# Proyecto 01: Conciliación Financiera y Detección de Discrepancias

**Dominio:** Fintech & Cross-border Payments  
**Contexto de Referencia:** Nubi (*PayPal, Wise, adquirentes locales*)  
**Stack Principal:** DuckDB, SQL (OLAP Window Functions), Python (Polars, Pydantic v2, FastAPI), PostgreSQL, Floci (Azure Emulator), Docker Compose (Alpine Linux), Marimo, Altair, Pytest-BDD, Excel Avanzado  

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

* [x] **Arquitectura Clean / Hexagonal (`src/reconciliation/`) + CLI Unificada (`Typer` + `bin/`) + `Makefile` DX Agnóstico:** Separación estricta en 4 capas (`domain`, `application`, `infrastructure`, `interfaces/cli`), inyección de dependencias (`ReconciliationContainer`), entrypoints ejecutables en `bin/` y contrato `make stack/{stage}`.
* [x] **Web Control Plane & Real-Time Webhook Ingestion API (FastAPI + Pydantic v2):** API RESTful de grado de producción (`src/reconciliation/interfaces/api/`) para ejecución de lotes, consultas de agregación, descarga de reportes y buffer de eventos en tiempo real con validación estricta de contratos en Rust (DTOs Pydantic v2) y documentación OpenAPI interactiva (`http://localhost:8000/docs`).
* [x] **Persistencia Transaccional de Auditoría Inmutable (PostgreSQL + Fallback Parquet):** Registro forense inmutable en tabla `audit_runs` firmado criptográficamente con SHA-256 (`PostgresAuditAdapter`), soportando contingencia transparente y desacoplada a almacenamiento columnar Parquet ante indisponibilidad de base de datos.
* [x] **Emulación Cloud Local (Floci Azure Emulator):** Emulador cloud local con Floci (`floci/floci-az:latest`, https://floci.io/az/) para Blob Storage y Key Vault en puerto 4577.
* [x] **Contenerización Declarativa Multi-Stage (Docker Compose + Alpine Linux):** Despliegue reproducible con imágenes `python:3.11-alpine` y `postgres:16-alpine`, especificación moderna `compose.yml` y prefijo canónico de producto `fintech-recon-*` (`fintech-recon-api`, `fintech-recon-db`, `fintech-recon-floci`).
* [x] **Generador de Datos Sintéticos Idempotente:** Generador determinista reproducible con Minor Currency Units (céntimos enteros), auto-limpieza de ciclos previos y tabla de auditoría Ground Truth (`GenerateSyntheticDataCommand` / `SyntheticDataGeneratorAdapter` / `shared/generators/reconciliation_generator.py`).
* [x] **SQL Reconciliation Engine:** Modelos analíticos (CTEs y Window Functions) implementados sobre DuckDB con 100% de coincidencia exacta vs Ground Truth (`src/reconciliation/infrastructure/persistence/sql/reconcile_movements.sql`, `RunReconciliationCommand`, `DuckDBAdapter`).
* [x] **Excel Audit Model:** Modelo interactivo con `COUNTA`, `COUNTIF`, `SUMIF`, `IF` anidado, tarjetas KPI y reglas de formato condicional de auditoría (`ExportExcelAuditCommand`, `OpenPyXLAuditExporterAdapter`, `docs/showcase/Fintech_Reconciliation_Audit_Model.xlsx`).
* [x] **Interactive RCA Dashboard (Marimo + DuckDB + Altair):** Aplicación reactiva para Análisis de Causa Raíz con filtros "What-If", 6 tarjetas KPI, 4 módulos gráficos y exportación estática autocontenida (`src/reconciliation/interfaces/web/marimo/reconciliation_rca.py`, `docs/showcase/rca_dashboard.html`).
* [x] **FinOps Threshold Monitoring & Alerting Guardrails:** Motor de evaluación de SLAs financieros (`EvaluateFinOpsGuardrailsCommand`, `config/finops_thresholds.json`) con reporte semafórico `RichConsoleAdapter` y despacho de payloads JSON vía `MultiChannelWebhookAdapter` para **Slack Block Kit**, **Microsoft Teams Adaptive Cards** y **WhatsApp Cloud API** (`data/processed/latest_alert_payload.json`).
* [x] **Pirámide de Testing Automatizado de 4 Niveles & Living Documentation BDD:** Suite integral de 40 pruebas automatizadas organizadas en 4 capas estrictas (`unit`, `integration`, `acceptance`, `e2e`) con 4 especificaciones Gherkin exhaustivas como documentación viva auditable y reportero visual Rich en terminal (`tests/conftest.py`, `docs/007-testing-strategy-and-quality-pyramid.md`).
* [x] **Showcase & Publicaciones Técnicas (`docs/`):**
  * [x] `docs/showcase/`: Libro interactivo de auditoría en Excel (`Fintech_Reconciliation_Audit_Model.xlsx`), aplicación estática de causa raíz (`rca_dashboard.html`) y resumen técnico para CMS (`portfolio-showcase.md`).
  * [x] `docs/publications/article.md`: Post técnico pilar de arquitectura de conciliación financiera (CMS-ready).
  * [x] `docs/publications/social-drafts/`: Lecciones aprendidas, carruseles, video scripts y prompts visuales (LinkedIn, X, TikTok).
* [x] **Documentación Técnica & Auditoría:**
  * [x] `docs/README.md`: Índice centralizado y orden de lectura de la documentación.
  * [x] `docs/001-walkthrough.md`: Guía de ejecución paso a paso (Golden Path en 14 Pasos) con comandos y 22 capturas de evidencia reales.
  * [x] `docs/002-excel-audit-guide.md`: Manual de interfaz de auditoría, signos contables y diccionario de columnas A–M.
  * [x] `docs/003-cfo-business-questions-and-insights.md`: Preguntas estratégicas del CFO, cuantificación de capital en riesgo y matriz de SLAs.
  * [x] `docs/004-rca-dashboard-usage-guide.md`: Guía operativa bloque a bloque del dashboard interactivo de Análisis de Causa Raíz en Marimo.
  * [x] `docs/005-finops-incident-response-and-guardrails.md`: Protocolo de escalamiento y monitoreo continuo de umbrales FinOps.
  * [x] `docs/006-architecture-and-solution-design.md`: Especificación de Arquitectura de Sistemas, Bounded Contexts, Diagramas C4/Data Flow y Blueprint de Solución Animado.
  * [x] `docs/007-testing-strategy-and-quality-pyramid.md`: Guía canónica de testing en datos, benchmark de herramientas de la industria y pirámide de 4 niveles.

---

## 💻 Cómo Probar y Explorar Interactivamente el Proyecto

El proyecto ofrece un contrato **Developer Experience (DX)** agnóstico de la tecnología mediante `make stack/{stage}` (que invoca internamente los ejecutables de `projects/proj-01-reconciliation/bin/`), permitiendo además ejecutar el ciclo de vida completo con un solo comando (`make stack/all`) o consultar la ayuda semántica de cada etapa con `make stack/<stage>/help`:

### 0. (Opcional) Sincronización de Entorno y Limpieza de Artefactos de Ciclos Previos

```bash
# Sincronizar dependencias uv (sync) y activar .githooks
make stack/setup

# Limpiar todos los artefactos generados (sub-targets disponibles: stack/clean/raw, stack/clean/processed, stack/clean/deliverables)
make stack/clean
```

### 1. Re-generación de Datasets Sintéticos (1,500 transacciones)

```bash
# Genera (generate) e ingesta los extractos sintéticos deterministas
make stack/ingest SEED=42 TXS=1500

# O invocando directamente el entrypoint CLI de bin/:
uv run python projects/proj-01-reconciliation/bin/ingest --seed 42 --transactions 1500
```

### 2. Ejecución del Pipeline Analítico DuckDB y Validación vs Ground Truth

```bash
# Concilia (reconcile) movimientos en DuckDB OLAP y valida contra Ground Truth
make stack/transform
# Salida esperada: Validación contra Ground Truth: 1500/1500 (100.00% coincidencia)

# O invocando directamente el entrypoint CLI de bin/:
uv run python projects/proj-01-reconciliation/bin/transform
```

### 3. Consultas Analíticas desde Terminal (CLI / DuckDB OLAP)

Puedes consultar el desglose ejecutivo por estado de auditoría y el ranking de severidad por divisa (calculado con *Window Functions* `DENSE_RANK` y `SUM() OVER`) directamente mediante los sub-targets agnósticos o los subcomandos de `bin/reconcile-cli`:

```bash
# 1. Desglose ejecutivo por estado de auditoría (COUNT, varianza neta USD y lag promedio):
make stack/transform/summary

# 2. Inspección de Window Functions: Top 2 mayores desvíos por divisa (DENSE_RANK & varianza acumulada):
make stack/transform/ranking TOP_N=2 LIMIT=8

# O invocando directamente los subcomandos de la CLI en bin/:
uv run python projects/proj-01-reconciliation/bin/reconcile-cli summary
uv run python projects/proj-01-reconciliation/bin/reconcile-cli ranking --top-n 2 --limit 8
```

### 4. Generación y Apertura del Modelo de Auditoría en Excel Interactivo

```bash
# Exporta el libro interactivo Excel (excel)
make stack/export/excel SAMPLE_SIZE=100
open projects/proj-01-reconciliation/docs/showcase/Fintech_Reconciliation_Audit_Model.xlsx
```

> 📘 Consulta la [Guía del Modelo de Auditoría en Excel](docs/002-excel-audit-guide.md) y [Preguntas de Negocio del CFO](docs/003-cfo-business-questions-and-insights.md) para conocer en detalle las convenciones contables, fórmulas vivas y diccionario de columnas A–M.

### 5. Dashboard Interactivo de Análisis de Causa Raíz (Marimo) y Exportación HTML

```bash
# 1. Modo Servidor Reactivo en vivo en http://localhost:2718 (con motor DuckDB + Python activo)
make stack/serve PORT=2718

# 2. Exportar como aplicación web estática autocontenida (o usar 'make stack/export' para Excel + HTML)
make stack/export/html

# 3. Abrir el reporte exportado directamente en el navegador (no requiere servidor activo)
open projects/proj-01-reconciliation/docs/showcase/rca_dashboard.html
```

> ℹ️ **Servidor Reactivo (`http://localhost:2718`) vs. Reporte HTML Estático (`rca_dashboard.html`):**
>
> * **Con `make stack/serve` (`http://localhost:2718/`):** Marimo levanta un servidor con un kernel Python + DuckDB en vivo; al cambiar cualquier filtro desplegable o el deslizador de varianza, DuckDB recalcula las consultas SQL y redibuja las tarjetas y gráficos en milisegundos.
> * **Al abrir `rca_dashboard.html` directamente (`open ...` sin live server):** El archivo es un **reporte web estático autocontenido** (`--no-include-code`) listo para compartir o alojar en un portafolio estático. No necesita servidor para visualizarse: conserva los gráficos interactivos Vega-Lite/Altair (con tooltips al pasar el cursor) y la instantánea global de las **1,500 transacciones** (mostrando las primeras 15 de 200 filas en la vista previa de la tabla).

**Evidencia Visual 5.1 (`http://localhost:2718/` — Modo Edición del Notebook Reactivo Marimo con `make stack/serve`):**

![Entorno de edición interactiva del notebook Marimo en http://localhost:2718](docs/assets/walkthrough/rca-marimo-edit-localhost-2718.png)

> 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Al ejecutar `make stack/serve PORT=2718` (`marimo edit`), `http://localhost:2718/` abre el **IDE del notebook reactivo (`reconciliation_rca.py`)**. Aquí se visualizan las celdas Python del grafo acíclico dirigido (DAG): la importación de `altair`, `duckdb`, `marimo` y `polars`, la verificación de existencia de `reconciled_movements.parquet` (con auto-reconstrucción vía `RunReconciliationCommand` si el archivo no existiera), la conexión `duckdb.connect(database=":memory:")` y la definición del banner institucional. Desde la barra flotante inferior derecha se pueden ejecutar las celdas (`▷`) o alternar en un clic a la **Vista de Aplicación (`⌘.` / icono de grilla)** para ocultar el código y ver únicamente el dashboard interactivo (cuya salida comienza exactamente como en la **Evidencia Visual 5.2**).

**Evidencia Visual 5.2 (`rca_dashboard.html` — Cabecera Institucional, Filtros Reactivos y 6 KPI Cards de Impacto Financiero):**

![Cabecera, filtros reactivos y 6 tarjetas KPI en rca_dashboard.html](docs/assets/walkthrough/rca-html-01-header-filters-kpis.png)

> 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Esta es la vista superior del reporte exportado `rca_dashboard.html` abierto directamente en el navegador. Muestra la botonera de **Filtros Reactivos de Investigación** (`Proveedor de Pago`, `Estado de Auditoría`, `Divisa Operativa` y `Varianza Mínima Absoluta`) seguida del **Resumen Ejecutivo**: de las **1,500 transacciones**, el **70.5% (`1,057` de `1,500`)** cuadraron automáticamente sin intervención humana (*Tasa STP Reactiva*), mientras que existen **443 anomalías/discrepancias** que acumulan una **varianza neta filtrada de `$3,591.44 USD`**, con una **exposición máxima individual de `$3,473.55 USD`** y siendo **`SETTLEMENT_LAG`** la anomalía más frecuente del lote.

**Evidencia Visual 5.3 (`rca_dashboard.html` — Mosaico de los 4 Módulos Diagnósticos de Causa Raíz en Altair):**

![Módulos diagnósticos reales del RCA Dashboard en rca_dashboard.html: FX Slippage, Fee Drift, Settlement Lag y Huérfanos](docs/assets/walkthrough/step-10b-rca-charts-showcase.png)

> 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Esta vista consolida los **4 módulos visuales de investigación forense** tal como se renderizan en `rca_dashboard.html` (y cuyos recortes individuales en alta resolución también están disponibles en `docs/assets/walkthrough/rca-html-02..05`):
>
> 1. **🔀 Módulo 1 · Deslizamiento Cambiario (`FX Slippage` — arriba izq.):** Gráfico de dispersión de tasa cambiaria implícita vs. varianza absoluta en dólares, cuantificando una **fuga agregada de `$1,700.87 USD` sobre `98` transacciones** con deslizamiento cambiario entre PayPal y Wise.
> 2. **💸 Módulo 2 · Auditoría de Tarifas (`Fee Drift` — arriba der.):** Histograma de comisión relativa donde la línea vertical roja marca el **`Umbral 5%`** contractual; identifica exactamente **`120` transacciones** que superan el tope del **5.0%** (en la franja del 6.5% al 8.0%) sobre un total de **`1,459` registros con fee calculable**.
> 3. **⏱️ Módulo 3 · Cuello de Botella Operativo (`Settlement Lag` — abajo izq.):** Distribución de horas de retraso en liquidación frente a la línea roja de **`SLA 72h`**, revelando una **mediana de retraso de `0.5h`** pero advirtiendo que **`470` transacciones caen en fin de semana / feriado** (barras naranjas), explicando los cuellos de botella de acreditación bancaria.
> 4. **👻 Módulo 4 · Diagnóstico de Pérdida de Eventos (`Orphan Ledger / Provider` — abajo der.):** Serie temporal diaria y gráfico de anillo por proveedor que aísla las **`80` transacciones huérfanas detectadas** con una **exposición neta de `$1,890.57 USD`**, distinguiendo entre cobros sin confirmación de pasarela (`ORPHAN_LEDGER`) y cobros sin asiento interno (`ORPHAN_PROVIDER`).

**Evidencia Visual 5.4 (`rca_dashboard.html` — Tabla de Anomalías Filtradas y Exportador CSV para Compliance):**

![Tabla de Anomalías Filtradas y Exportador CSV en rca_dashboard.html](docs/assets/walkthrough/rca-html-06-table-and-csv-export.png)

> 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** En el cierre del reporte `rca_dashboard.html` vemos la **Tabla de Anomalías Filtradas (`443` registros, mostrando `200` ordenados de mayor a menor varianza, encabezados por `TX-101285` con `$3,473.55 USD` y `TX-100171` con `$3,451.75 USD`)** junto con el bloque **📥 Exportador de Evidencias para Compliance**, cuyo botón **`⬇️ Descargar 443 anomalías filtradas (.csv)`** permite al auditor descargar al instante la planilla de respaldo para reclamos bancarios o ajustes contables.

> 📘 Consulta la [**Guía de Uso del Dashboard RCA Interactivo (Desglose Bloque a Bloque en `http://localhost:2718/` y `rca_dashboard.html`)**](docs/004-rca-dashboard-usage-guide.md) para revisar la especificación técnica, la captura individual y la interpretación de negocio de cada uno de los **8 bloques** que componen `src/reconciliation/interfaces/web/marimo/reconciliation_rca.py`.

### 6. Monitoreo FinOps de Umbrales y Despacho de Alertas (SLA Guardrails)

```bash
# Evalúa los 4 SLA Gates (guardrails) y exporta el payload Slack/Teams/WhatsApp
make stack/monitor STRICT=false
```

> 📘 Consulta la [Guía de Monitoreo FinOps y Respuesta a Incidentes](docs/005-finops-incident-response-and-guardrails.md) para el runbook de escalamiento por severidad (`INFO`, `WARNING`, `CRITICAL`).

### 7. Control Plane HTTP & API de Ingesta en Tiempo Real (FastAPI + Pydantic v2)

El proyecto expone un servidor RESTful institucional de alto rendimiento con validación estricta de esquemas en Rust (Pydantic v2) y documentación Swagger/OpenAPI viva:

```bash
# Iniciar el servidor API en el puerto 8000
make stack/serve/api API_PORT=8000

# O invocar directamente el entrypoint ejecutable
./bin/api --port 8000
```

- **Swagger UI interactivo:** `http://localhost:8000/docs`
- **ReDoc alternativo:** `http://localhost:8000/redoc`
- **Healthcheck & Telemetría:** `GET /api/v1/health`
- **Ejecución Batch & Auditoría:** `POST /api/v1/reconciliation/run`, `GET /api/v1/reconciliation/audit-runs`
- **Consultas Analíticas:** `GET /api/v1/reconciliation/summary`, `GET /api/v1/reconciliation/rankings`
- **FinOps Guardrails:** `GET /api/v1/finops/guardrails`
- **Descarga de Entregables:** `GET /api/v1/reports/excel`, `GET /api/v1/reports/rca-html`
- **Ingesta Webhooks en Tiempo Real:** `POST /api/v1/webhooks/paypal`, `POST /api/v1/webhooks/wise`, `POST /api/v1/webhooks/ledger`

### 8. Despliegue Contenerizado Declarativo con Docker Compose y Profiles (SDLC Personas)

El stack productivo se encuentra orquestado mediante el estándar moderno `compose.yml` bajo el namespace de proyecto `fintech-recon`, con servicios y contenedores agnósticos (`db`, `floci`, `api`), imágenes ultra-livianas de **Alpine Linux** (`python:3.11-alpine`, `postgres:16-alpine`), y el emulador cloud **Floci** (`floci/floci-az:latest`).

El archivo implementa **Profiles** orientados al ciclo de vida del software (SDLC personas):
- **`dev`**: Levanta solo dependencias de backend (`db`, `floci`) para que el desarrollador programe en su máquina con `uv run` o Marimo sin bloquear puertos locales.
- **`test`**: Levanta las dependencias (`db`, `floci`) necesarias para suites de integración y testing en CI/CD.
- **`infra`**: Modo operador de plataforma para gestionar la persistencia y la nube emulada.
- **`full`** *(default)*: Levanta el cluster integral de principio a fin (`db`, `floci` y `api` contenerizada).

```bash
# 1. Flujo de Desarrollo Local (Developer / Backing Services only: db + floci):
make stack/docker/dev

# 2. Levantar el stack completo en segundo plano (Full Stack: db + floci + api):
make stack/docker/up

# 3. Verificar el estado y healthchecks de los contenedores:
make stack/docker/ps

# 4. Seguir los logs consolidados del cluster:
make stack/docker/logs

# 5. Detener y remover los contenedores:
make stack/docker/down
```

### 9. Ejecución de la Pirámide de Calidad de 4 Niveles y Quality Gate

El proyecto implementa una **Pirámide de Testing Automatizado de 4 Niveles** (**63 tests** en total) con **BDD Living Documentation** y pruebas de subproceso de caja negra:

```text
                           ▲
                          / \
                         / E2E \       Nivel 4: Subprocess Black-Box Pipelines (5 tests)
                        /-------\      make stack/test/e2e
                       /   BDD   \     Nivel 3: Acceptance & Living Documentation (18 tests)
                      /-----------\    make stack/test/acceptance
                     / Integration \   Nivel 2: Storage, DuckDB, OpenPyXL, RCA & FastAPI (21 tests)
                    /---------------\  make stack/test/integration
                   /   Unit Tests    \ Nivel 1: Domain Models, Money & Pydantic DTOs (19 tests)
                  /-------------------\ make stack/test/unit
```

```bash
# 1. Ejecutar capas específicas de la pirámide de testing:
make stack/test/unit          # Nivel 1: Modelos puros, Money, invariantes y DTOs Pydantic v2 (19 tests)
make stack/test/integration   # Nivel 2: DuckDB, Parquet, OpenPyXL, RCA, Postgres y FastAPI (21 tests)
make stack/test/acceptance    # Nivel 3: 4 Features Gherkin BDD (contratos de negocio y SLA) (18 tests)
make stack/test/e2e           # Nivel 4: Ejecución real de binarios en bin/ por subproceso (5 tests)

# 2. Ejecutar la suite completa de 63 tests con reporte visual Rich:
make stack/test

# 3. Ejecutar el Quality Gate estático y dinámico (Ruff linter + Ruff formatter + 63 tests):
make stack/check

# 4. O ejecutar todo el pipeline de principio a fin (golden-path):
make stack/all
```

> 📘 Consulta la [**Estrategia de Testing y Pirámide de Calidad de 4 Niveles**](docs/007-testing-strategy-and-quality-pyramid.md) para la comparativa metodológica contra software tradicional, benchmark de herramientas de la industria (Great Expectations, dbt tests, SodaCL, AWS Deequ, Evidently AI) y auditoría formal de los 4 features BDD.

---

## 📂 Estructura del Proyecto (Vertical Slice Architecture)

```text
proj-01-reconciliation/
├── Dockerfile                                     # Imagen multi-stage optimizada para Alpine Linux (python:3.11-alpine)
├── Makefile                                       # Implementación encapsulada de targets make stack/...
├── README.md                                      # Visión general y bienvenida del proyecto
├── TREE.txt                                       # Mapa exhaustivo de archivos y directorios del proyecto
├── bin/                                           # Entrypoints ejecutables de línea de comandos y API
│   ├── api                                        # Entrypoint ejecutable de servidor FastAPI Control Plane (:8000)
│   ├── reconcile-cli                              # CLI unificada Typer (ingest, reconcile, summary, export-*, serve-rca, guardrails)
│   ├── ingest                                     # Wrapper ejecutable para ingesta sintética
│   ├── transform                                  # Wrapper ejecutable para conciliación SQL DuckDB
│   ├── export                                     # Wrapper ejecutable para exportación Excel y HTML
│   ├── serve                                      # Wrapper ejecutable para servidor interactivo Marimo (:2718)
│   └── monitor                                    # Wrapper ejecutable para evaluación FinOps SLA Guardrails
├── compose.yml                                    # Orquestación declarativa Docker Compose (PostgreSQL, Floci, FastAPI)
├── config/
│   └── finops_thresholds.json                     # Umbrales contractuales de los 4 SLA Gates FinOps
├── data/
│   ├── raw/                                       # Extractos sintéticos CSV/Parquet y Ground Truth
│   └── processed/                                 # Datasets conciliados y audit_runs_history.parquet
├── docs/
│   ├── README.md                                  # Índice central y orden de lectura de documentación
│   ├── 001-walkthrough.md                         # Guía de ejecución paso a paso (Golden Path en 14 Pasos)
│   ├── 002-excel-audit-guide.md                   # Manual de interfaz contable, signos y columnas Excel
│   ├── 003-cfo-business-questions-and-insights.md # Preguntas estratégicas e insights para el CFO
│   ├── 004-rca-dashboard-usage-guide.md           # Guía bloque a bloque del dashboard RCA (http://localhost:2718)
│   ├── 005-finops-incident-response-and-guardrails.md # Runbook de monitoreo FinOps y alertas SLA
│   ├── 006-architecture-and-solution-design.md   # Arquitectura de Sistemas, Bounded Contexts y Blueprint de Solución
│   ├── 007-testing-strategy-and-quality-pyramid.md# Estrategia de Testing y Pirámide de Calidad de 4 Niveles
│   ├── assets/
│   │   └── walkthrough/                           # Capturas reales de evidencia CLI, Excel, Marimo (:2718) y HTML
│   ├── publications/                              # Material editorial y difusión
│   │   ├── article.md                             # Artículo técnico pilar (~9 min) para CMS
│   │   └── social-drafts/                         # Borradores para LinkedIn, X y video
│   └── showcase/                                  # Entregables interactivos de demostración
│       ├── Fintech_Reconciliation_Audit_Model.xlsx# Modelo de auditoría en Excel descargable
│       ├── portfolio-showcase.md                  # Ficha técnica y métricas para CMS
│       └── rca_dashboard.html                     # Reporte interactivo estático del Dashboard RCA
├── src/
│   └── reconciliation/                            # Paquete Vertical Slice Architecture
│       ├── shared_kernel/                         # Value Objects transversales (Money, Currency, AuditStatus, DomainEvent)
│       ├── reconciliation_engine/                 # Slice 1: Motor OLAP DuckDB, Ingesta, Summary y Rankings
│       │   ├── domain/                            # Entidades (LedgerEntry, Statements, GroundTruth), eventos y servicios
│       │   ├── application/                       # Commands (generate, reconcile), Queries (summary, ranking) y Puertos
│       │   └── infrastructure/                    # Adaptadores DuckDB, Parquet, PostgresAuditAdapter y SQL analítico
│       ├── finops_monitoring/                     # Slice 2: Guardrails SLA, severidades y alertas multicanal
│       │   ├── domain/                            # FinOpsThresholds, RuleEvaluation, GuardrailReport y reglas SLA
│       │   ├── application/                       # EvaluateFinOpsGuardrailsCommand & Handler
│       │   └── infrastructure/                    # Adaptadores Rich Console y Webhooks (Slack/Teams/WhatsApp)
│       ├── audit_reporting/                       # Slice 3: Modelo y Reportes de Auditoría Excel
│       │   ├── application/                       # ExportExcelAuditCommand & Handler
│       │   └── infrastructure/                    # OpenPyXLAuditExporterAdapter
│       ├── rca_analytics/                         # Slice 4: Investigación de Causa Raíz (RCA) & Marimo
│       │   ├── application/                       # GetRCAAnalyticsQuery & Handler
│       │   └── interfaces/web/marimo/             # Aplicación reactiva Marimo (reconciliation_rca.py)
│       └── interfaces/                            # Ensamblaje y Driving Adapters
│           ├── api/                               # FastAPI Control Plane (routers: recon, finops, reports, webhooks)
│           │   ├── app.py                         # Instancia FastAPI con OpenAPI docs
│           │   ├── dependencies.py                # Inyección de dependencias
│           │   ├── dtos/                          # Contratos de datos validados con Pydantic v2
│           │   └── routers/                       # Endpoints HTTP modulares
│           └── cli/                               # Typer CLI unificada (app.py) e Inyección (container.py)
└── tests/
    ├── conftest.py                                # Reportero visual Rich y fixtures compartidas
    ├── unit/                                      # Nivel 1: Modelos de dominio puros, Money y DTOs Pydantic v2
    │   ├── api/                                   # Validación de esquemas y rechazo 422 de payloads
    │   ├── shared_kernel/                         # Value Objects (Money, Currency, AuditStatus)
    │   ├── reconciliation_engine/                 # Entidades y arquitectura hexagonal
    │   └── finops_monitoring/                     # Reglas de SLA, severidades y thresholds
    ├── integration/                               # Nivel 2: Adaptadores I/O (DuckDB, Parquet, OpenPyXL, RCA, Postgres & API)
    │   ├── api/                                   # Pruebas de integración HTTP de endpoints FastAPI
    │   ├── reconciliation_engine/                 # DuckDB OLAP, PostgresAuditAdapter (checksum SHA256) y Parquet
    │   ├── finops_monitoring/                     # Alertas webhook y monitor de guardrails
    │   ├── audit_reporting/                       # Generador Excel OpenPyXL con fórmulas vivas
    │   └── rca_analytics/                         # Consultas analíticas forenses de RCA
    ├── acceptance/                                # Nivel 3: Living Documentation BDD (4 Features Gherkin)
    │   ├── features/                              # 01 Ingestión, 02 Anomalías, 03 FinOps SLA, 04 Excel
    │   └── step_defs/                             # Step definitions modulares (test_01..04_steps.py)
    └── e2e/                                       # Nivel 4: Subprocesos de caja negra sobre ejecutables CLI en bin/
```
