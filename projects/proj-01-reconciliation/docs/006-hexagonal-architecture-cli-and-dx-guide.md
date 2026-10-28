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
        MK_ROOT["Root Makefile<br/>make stack/{setup,clean,ingest,transform,export,serve,monitor,check}"]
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
No importa ninguna librería externa (`duckdb`, `polars`, `openpyxl`, `pydantic` ni `rich`); utiliza exclusivamente la librería estándar de Python (`dataclasses`, `enum`, `datetime`, `typing`):
* **`value_objects.py`:**
  * `Money`: Value Object inmutable (`@dataclass(frozen=True)`) expresado en **Minor Currency Units** (`amount_cents: int`, `currency: Currency`) para erradicar errores de punto flotante IEEE 754.
  * `Currency`, `AuditStatus`, `ActionRequired`, `SeverityLevel`, `OverallHealthStatus`.
* **`entities.py`:** Entidades y agregados del dominio (`LedgerEntry`, `PayPalStatementRow`, `WiseStatementRow`, `ReconciliationGroundTruth`, `ReconciliationMatch`, `AlertChannelsConfig`, `FinOpsThresholds`, `RuleEvaluation`, `GuardrailReport`).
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
  * `GetRCAAnalyticsQuery` / `GetRCAAnalyticsHandler`

### 2.3. Anillo 3 — `infrastructure/` (`src/reconciliation/infrastructure/`)
Implementa los puertos de `application/ports/` con tecnologías concretas:
* `persistence/duckdb_adapter.py` (`DuckDBAdapter`): Motor analítico OLAP en memoria.
* `persistence/parquet_storage_adapter.py` (`ParquetStorageAdapter`): Almacenamiento columnar idempotente.
* `generators/synthetic_generator_adapter.py` (`SyntheticDataGeneratorAdapter`): Generador sintético determinista.
* `exporters/openpyxl_excel_adapter.py` (`OpenPyXLAuditExporterAdapter`): Generador del libro `Fintech_Reconciliation_Audit_Model.xlsx`.
* `notifications/webhook_notifier_adapter.py` (`MultiChannelWebhookAdapter`): Constructor y despachador de payloads para **Slack Block Kit**, **Microsoft Teams Adaptive Cards** y **WhatsApp Cloud API**.
* `notifications/rich_console_adapter.py` (`RichConsoleAdapter`): Renderizador visual en terminal con `Rich`.

### 2.4. Anillo 4 — `interfaces/cli/` y `bin/`
* `interfaces/cli/container.py` (`ReconciliationContainer`): Inyector de dependencias que conecta `infrastructure` con `application`.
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

### 4.1. Comandos Canónicos Agnósticos (Recomendados)

Estos targets representan el **mapa mental estándar del ciclo de vida de datos** en todo el laboratorio (`PROJECT ?= proj-01-reconciliation`):

| Comando Canónico | Sub-Targets Disponibles | Parámetros Configurables | Acción Encapsulada en `proj-01` |
| :--- | :--- | :--- | :--- |
| `make stack/setup` | — | — | Sincroniza entorno `uv sync --all-groups` y activa `.githooks`. |
| `make stack/clean` | `stack/clean/raw`<br/>`stack/clean/processed`<br/>`stack/clean/deliverables` | `PROJECT` | Elimina de forma idempotente los artefactos generados en corridas previas. |
| `make stack/ingest` | — | `SEED=42` `TXS=1500` | Ejecuta `bin/ingest` (`GenerateSyntheticDataCommand`). |
| `make stack/transform` | `stack/transform/summary` | `VALIDATE=true` | Ejecuta `bin/transform` (`RunReconciliationCommand` + validación 100% vs Ground Truth). |
| `make stack/export` | `stack/export/excel`<br/>`stack/export/html` | `FORMAT=all\|excel\|html`<br/>`SAMPLE_SIZE=100` | Ejecuta `bin/export` para generar `.xlsx` y/o `rca_dashboard.html`. |
| `make stack/serve` | — | `PORT=2718` | Ejecuta `bin/serve` (levanta el servidor Marimo en `http://localhost:2718`). |
| `make stack/monitor` | — | `STRICT=false` `CONFIG=...` | Ejecuta `bin/monitor` (`EvaluateFinOpsGuardrailsCommand` + webhooks). |
| `make stack/check` | `stack/check/lint`<br/>`stack/check/format`<br/>`stack/check/unit`<br/>`stack/check/integration`<br/>`stack/check/bdd`<br/>`stack/check/test` | `SCOPE=all\|lint\|format\|test\|unit\|integration\|bdd` | Ejecuta el quality gate (`ruff check`, `ruff format --check` y `pytest`). |
| `make stack/golden-path` | — | Todos los anteriores | Ejecuta la secuencia completa de 14 pasos (`clean → ingest → transform → export → monitor → check`). |

### 4.2. Aliases de Retrocompatibilidad (`BACKWARD-COMPATIBILITY-ALIAS`)

> [!WARNING]
> **Aliases Marcados para Futura Depreciación / Remoción:** Los siguientes targets existen exclusivamente como **aliases de retrocompatibilidad (`BACKWARD-COMPATIBILITY-ALIAS [DEPRECATION-CANDIDATE]`)** hacia los targets canónicos agnósticos. Están claramente discriminados tanto en el `Makefile` como en la salida de terminal para facilitar su eventual eliminación cuando se decida retirarlos.

| Alias de Retrocompatibilidad (`DEPRECATED-CANDIDATE`) | Redirige a (Target Canónico Agnóstico) | Estado |
| :--- | :--- | :--- |
| `make stack/sync` | `make stack/setup` | `BACKWARD-COMPATIBILITY-ALIAS` |
| `make stack/generate` | `make stack/ingest` | `BACKWARD-COMPATIBILITY-ALIAS` |
| `make stack/reconcile` | `make stack/transform` | `BACKWARD-COMPATIBILITY-ALIAS` |
| `make stack/excel` | `make stack/export/excel` | `BACKWARD-COMPATIBILITY-ALIAS` |
| `make stack/rca` | `make stack/serve` | `BACKWARD-COMPATIBILITY-ALIAS` |
| `make stack/guardrails` | `make stack/monitor` | `BACKWARD-COMPATIBILITY-ALIAS` |
| `make stack/test` | `make stack/check/test` | `BACKWARD-COMPATIBILITY-ALIAS` |

