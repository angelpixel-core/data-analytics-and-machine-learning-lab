# 006 - Guía de Arquitectura Clean/Hexagonal, CLI (`Typer` + `bin/`) y `Makefile` Agnóstico (`make stack/...`) 🏛️

---

## 1. Propósito de esta Guía

Este documento describe la arquitectura de software de grado de producción del **Proyecto 01 (`projects/proj-01-reconciliation`)**, estructurada bajo **Clean / Hexagonal Architecture (Ports & Adapters)** dentro del paquete `src/reconciliation/`, expuesta a través de una **CLI declarativa en `Typer`**, ejecutables desacoplados en `bin/` y un contrato de automatización **Developer Experience (DX)** mediante `Makefile` (`make stack/{stage}`).

---

## 2. Arquitectura Clean / Hexagonal (4 Anillos Concéntricos)

La regla de dependencia se aplica de forma estricta de afuera hacia adentro: **`interfaces` → `application` → `domain`**, mientras que **`infrastructure` implementa los puertos (`ports`) definidos en `application`**.

```mermaid
flowchart TB
    subgraph DX["🛠️ Developer Experience (Makefile & bin/)"]
        MK_ROOT["Root Makefile<br/>make stack/{setup,clean,ingest,transform,export,serve,monitor,check,all}"]
        MK_PROJ["projects/proj-01-reconciliation/Makefile"]
        BIN["projects/proj-01-reconciliation/bin/*<br/>reconcile-cli | ingest | transform | export | serve | monitor"]
        MK_ROOT -->|Delega por PROJECT| MK_PROJ
        MK_PROJ --> BIN
    end

    subgraph INTERFACES["🔌 4. Capa Interfaces (Primary / Driving Adapters)"]
        CLI["src/reconciliation/interfaces/cli/app.py (Typer CLI)"]
        DI["src/reconciliation/interfaces/cli/container.py (Dependency Injection)"]
        RCA["notebooks/reconciliation_rca.py (Marimo App)"]
        BIN --> CLI
        CLI --> DI
        RCA --> APP_Q
    end

    subgraph APPLICATION["⚙️ 2. Capa Application (Use Cases, Commands, Queries & Ports)"]
        APP_CMD["commands/<br/>• GenerateSyntheticDataCommand<br/>• RunReconciliationCommand<br/>• ExportExcelAuditCommand<br/>• EvaluateFinOpsGuardrailsCommand"]
        APP_Q["queries/<br/>• GetReconciliationSummaryQuery<br/>• GetRCAAnalyticsQuery"]
        PORTS["ports/ (Protocols)<br/>• LedgerRepositoryPort & StatementProviderPort<br/>• ReconciliationEnginePort & SyntheticGeneratorPort<br/>• AuditWorkbookExporterPort & AlertNotifierPort"]
        DI --> APP_CMD
        DI --> APP_Q
        APP_CMD --> PORTS
        APP_Q --> PORTS
    end

    subgraph DOMAIN["💎 1. Capa Domain (Pure Business Logic — Zero External Deps)"]
        VO["value_objects.py<br/>Money (MinorCurrencyUnits), Currency, AuditStatus, SeverityLevel"]
        ENT["entities.py<br/>LedgerEntry, StatementRow, ReconciliationMatch, FinOpsThresholds"]
        EVT["events.py & services.py<br/>classify_audit_movement(), evaluate_sla_rules()"]
        APP_CMD --> DOMAIN
        APP_Q --> DOMAIN
    end

    subgraph INFRA["🏗️ 3. Capa Infrastructure (Secondary / Driven Adapters)"]
        AD_DUCK["persistence/duckdb_adapter.py (DuckDBAdapter)"]
        AD_PARQ["persistence/parquet_storage_adapter.py (ParquetStorageAdapter)"]
        AD_GEN["generators/synthetic_generator_adapter.py (SyntheticDataGeneratorAdapter)"]
        AD_XLSX["exporters/openpyxl_excel_adapter.py (OpenPyXLAuditExporterAdapter)"]
        AD_NOTIF["notifications/<br/>webhook_notifier_adapter.py (Slack/Teams/WhatsApp)<br/>rich_console_adapter.py (RichConsoleAdapter)"]
        AD_DUCK -.->|Implementa| PORTS
        AD_PARQ -.->|Implementa| PORTS
        AD_GEN -.->|Implementa| PORTS
        AD_XLSX -.->|Implementa| PORTS
        AD_NOTIF -.->|Implementa| PORTS
    end
```

### 2.1. Anillo 1 — `domain/` (`src/reconciliation/domain/`)
No importa ninguna librería externa (`duckdb`, `polars`, `openpyxl`, `pydantic` ni `rich`); utiliza exclusivamente la librería estándar de Python (`dataclasses`, `enum`, `datetime`, `typing`, `json`):
* **`value_objects.py`:**
  * `Money`: Value Object inmutable (`@dataclass(frozen=True)`) expresado en **Minor Currency Units** (`amount_cents: int`, `currency: Currency`) para erradicar errores de punto flotante IEEE 754.
  * `Currency`, `AuditStatus`, `ActionRequired`, `SeverityLevel`, `OverallHealthStatus`.
* **`entities.py`:** Entidades y agregados del dominio (`LedgerEntry`, `PayPalStatementRow`, `WiseStatementRow`, `ReconciliationGroundTruth`, `ReconciliationMatch`, `AlertChannelsConfig`, `FinOpsThresholds` con factory `from_json_file()`, `RuleEvaluation`, `GuardrailReport` con serializador nativo `to_dict()`).
* **`events.py`:** Eventos de dominio inmutables (`ReconciliationCompletedEvent`, `SLABreachDetectedEvent`).
* **`services.py`:** Servicios de dominio puros (`classify_audit_movement()` y `evaluate_sla_rules()`).

### 2.2. Anillo 2 — `application/` (`src/reconciliation/application/`)
Orquesta los casos de uso mediante **Commands**, **Queries** y **Ports**:
* **Puertos (`application/ports/`):** Contratos abstractos (`typing.Protocol`) que desacoplan el caso de uso de la tecnología subyacente:
  * `LedgerRepositoryPort`, `StatementProviderPort`, `ReconciliationStoragePort` (`repositories.py`).
  * `ReconciliationEnginePort`, `SyntheticGeneratorPort`, `AuditWorkbookExporterPort` (`engines.py`).
  * `AlertNotifierPort` (`notifications.py`).
* **Command Handlers (`application/commands/`):**
  * `GenerateSyntheticDataCommand` / `GenerateSyntheticDataHandler`
  * `RunReconciliationCommand` / `RunReconciliationHandler`
  * `ExportExcelAuditCommand` / `ExportExcelAuditHandler`
  * `EvaluateFinOpsGuardrailsCommand` / `EvaluateFinOpsGuardrailsHandler`
* **Query Handlers (`application/queries/`):**
  * `GetReconciliationSummaryQuery` / `GetReconciliationSummaryHandler`
  * `GetTopVariancesByCurrencyQuery` / `GetTopVariancesByCurrencyHandler`
  * `GetRCAAnalyticsQuery` / `GetRCAAnalyticsHandler`

### 2.3. Anillo 3 — `infrastructure/` (`src/reconciliation/infrastructure/`)
Implementa los puertos de `application/ports/` mediante clases adaptadoras puras (sin funciones procedimentales sueltas):
* `persistence/duckdb_adapter.py` (`DuckDBAdapter`): Motor analítico OLAP en memoria (`reconcile()`, `evaluate_guardrails()`, `evaluate_guardrails_dataframe()`, `fetch_summary_by_status()`, `fetch_filtered_movements()`).
* `persistence/parquet_storage_adapter.py` (`ParquetStorageAdapter`): Almacenamiento columnar idempotente.
* `generators/synthetic_generator_adapter.py` (`SyntheticDataGeneratorAdapter`): Generador sintético determinista.
* `exporters/openpyxl_excel_adapter.py` (`OpenPyXLAuditExporterAdapter`): Generador del libro `Fintech_Reconciliation_Audit_Model.xlsx` (`build_workbook()`, `export_workbook()`).
* `notifications/webhook_notifier_adapter.py` (`MultiChannelWebhookAdapter`): Constructor y despachador de payloads (`build_payload()`, `notify()`) para **Slack Block Kit**, **Microsoft Teams Adaptive Cards** y **WhatsApp Cloud API**.
* `notifications/rich_console_adapter.py` (`RichConsoleAdapter`): Renderizador visual en terminal con `Rich` (`render_report()`, `notify()`).

### 2.4. Anillo 4 — `interfaces/cli/` y `bin/`
* `interfaces/cli/container.py` (`ReconciliationContainer`, `build_container()`): Inyector de dependencias que conecta `infrastructure` con `application`.
* `interfaces/cli/app.py`: Aplicación `Typer` con subcomandos tipados (`ingest`, `reconcile`, `summary`, `export-excel`, `export-html`, `serve-rca`, `guardrails`).
* `projects/proj-01-reconciliation/bin/`: Ejecutables POSIX (`reconcile-cli`, `ingest`, `transform`, `export`, `serve`, `monitor`) que delegan en la CLI.

---

## 3. Componentes Candidatos a Extracción en `shared/` (`INFO:` / `TODO:`)

Cada módulo de `domain/` e `infrastructure/` que posee semántica transversal para los proyectos `proj-02-trading-anomaly`, `proj-03-credit-scoring` y `proj-04-messaging-bi` incluye etiquetas explícitas `# INFO: [SHARED-CANDIDATE]` y `# TODO(shared-extraction):`:

| Módulo Actual en `proj-01` | Destino Futuro en `shared/` | Razón de Reutilización Multi-Proyecto |
| :--- | :--- | :--- |
| `domain/value_objects.py` (`Money`, `Currency`, `SeverityLevel`) | `shared/domain/value_objects.py` | Aritmética entera en céntimos y niveles de severidad aplican a Trading (`proj-02`) y Credit Scoring (`proj-03`). |
| `infrastructure/persistence/duckdb_adapter.py` (`DuckDBAdapter`) | `shared/infrastructure/persistence/duckdb_adapter.py` | Consultas vectorizadas OLAP sobre Parquet son comunes a los 4 proyectos del laboratorio. |
| `infrastructure/persistence/parquet_storage_adapter.py` (`ParquetStorageAdapter`) | `shared/infrastructure/persistence/parquet_storage_adapter.py` | Lectura/escritura idempotente de datasets `raw/` y `processed/`. |
| `infrastructure/notifications/webhook_notifier_adapter.py` (`MultiChannelWebhookAdapter`) | `shared/infrastructure/notifications/webhook_notifier_adapter.py` | Despacho de alertas a Slack, Teams y WhatsApp reutilizable en anomalías de trading (`proj-02`) y BI (`proj-04`). |
| `infrastructure/notifications/rich_console_adapter.py` (`RichConsoleAdapter`) | `shared/infrastructure/notifications/rich_console_adapter.py` | Reportes ejecutivos semafóricos en terminal para todos los pipelines del monorepo. |

---

## 4. Contrato DX Agnóstico con `Makefile` (`make stack/{stage}`)

Estos targets representan el **mapa mental canónico y único del ciclo de vida de datos** en todo el laboratorio (`PROJECT ?= proj-01-reconciliation`). Cada etapa incluye además su propio sub-target de ayuda (`make stack/<stage>/help`) donde se detalla la semántica de dominio asociada (`sync`, `generate`, `reconcile`, `excel`, `rca`, `guardrails`, `test`, `golden-path`):

| Comando Canónico | Palabra Clave en `help` | Sub-Targets Disponibles | Parámetros Configurables | Acción Encapsulada en `proj-01` |
| :--- | :--- | :--- | :--- | :--- |
| `make stack/setup` | `[sync]` | `stack/setup/help` | — | Sincroniza (`sync`) entorno `uv sync --all-groups` y activa `.githooks`. |
| `make stack/clean` | `[clean]` | `stack/clean/raw`<br/>`stack/clean/processed`<br/>`stack/clean/deliverables`<br/>`stack/clean/help` | `PROJECT` | Limpia (`clean`) de forma idempotente los artefactos generados en corridas previas. |
| `make stack/ingest` | `[generate]` | `stack/ingest/help` | `SEED=42` `TXS=1500` | Ejecuta `bin/ingest` (`GenerateSyntheticDataCommand`: genera `generate` datos sintéticos). |
| `make stack/transform` | `[reconcile]` | `stack/transform/summary`<br/>`stack/transform/ranking`<br/>`stack/transform/help` | `VALIDATE=true` `TOP_N=2` `LIMIT=8` | Ejecuta `bin/transform` (`RunReconciliationCommand`: concilia `reconcile` en DuckDB + valida 100% vs Ground Truth y expone consultas `summary` y `ranking`). |
| `make stack/export` | `[excel\|html]` | `stack/export/excel`<br/>`stack/export/html`<br/>`stack/export/help` | `FORMAT=all\|excel\|html`<br/>`SAMPLE_SIZE=100` | Ejecuta `bin/export` para exportar el modelo `excel` (`.xlsx`) y/o reporte `html` (`rca_dashboard.html`). |
| `make stack/serve` | `[rca]` | `stack/serve/help` | `PORT=2718` | Ejecuta `bin/serve` (sirve el dashboard interactivo `rca` en Marimo sobre `http://localhost:2718`). |
| `make stack/monitor` | `[guardrails]` | `stack/monitor/help` | `STRICT=false` `CONFIG=...` | Ejecuta `bin/monitor` (`EvaluateFinOpsGuardrailsCommand`: evalúa SLA `guardrails` + webhooks). |
| `make stack/check` | `[test\|lint]` | `stack/check/lint`<br/>`stack/check/format`<br/>`stack/check/unit`<br/>`stack/check/integration`<br/>`stack/check/bdd`<br/>`stack/check/test`<br/>`stack/check/help` | `SCOPE=all\|lint\|format\|test\|unit\|integration\|bdd` | Ejecuta el quality gate (`ruff check`, `ruff format --check` y la pirámide `test` en `pytest`). |
| `make stack/all` | `[golden-path]` | `stack/all/help` | Todos los anteriores | Ejecuta el pipeline completo de punta a punta (`golden-path`: `clean → ingest → transform → export → monitor → check`). |
