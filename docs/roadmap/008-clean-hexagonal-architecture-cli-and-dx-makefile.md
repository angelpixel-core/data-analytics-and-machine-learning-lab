# 008 - Refactorización Clean/Hexagonal Architecture, CLI Unificada (`Typer` + `bin/`) y `Makefile` Agnóstico (`make stack/...`) 🏛️

---

## 1. Visión y Objetivos

Este roadmap formaliza la refactorización integral del **Proyecto 01 (`projects/proj-01-reconciliation`)** hacia una **Arquitectura Limpia / Hexagonal (Ports & Adapters)** combinada con una capa de **Command Line Interface (CLI)** declarativa (`Typer` + ejecutables en `bin/`) y un contrato universal de **Developer Experience (DX)** mediante `Makefile` (`make stack/{stage}`).

1. **Clean / Hexagonal Architecture (4 Anillos Concéntricos en `src/reconciliation/`):**
   - `domain/`: Entidades (`LedgerEntry`, `StatementRow`, `ReconciliationMatch`, `FinOpsThresholds`), Value Objects (`Money` en *Minor Currency Units*, `Currency`, `AuditStatus`), Eventos de Dominio y Servicios puros sin dependencias externas.
   - `application/`: Casos de uso bajo patrón Command & Query (`GenerateSyntheticDataCommand`, `RunReconciliationCommand`, `ExportExcelAuditCommand`, `EvaluateFinOpsGuardrailsCommand`, `GetReconciliationSummaryQuery`, `GetRCAAnalyticsQuery`) y Puertos abstractos (`LedgerRepositoryPort`, `StatementProviderPort`, `ReconciliationEnginePort`, `AuditWorkbookExporterPort`, `AlertNotifierPort`).
   - `infrastructure/`: Adaptadores secundarios concretos (`DuckDBAdapter`, `ParquetStorageAdapter`, `SyntheticDataGeneratorAdapter`, `OpenPyXLAuditExporterAdapter`, `MultiChannelWebhookAdapter` para Slack/Teams/WhatsApp y `RichConsoleAdapter`).
   - `interfaces/cli/`: Adaptadores primarios CLI estructurados con `Typer` e Inyección de Dependencias (`ReconciliationContainer`), invocados por los entrypoints de `bin/`.
2. **Discriminación Explícita de Candidatos a `shared/` (`INFO:` / `TODO:`):**
   - Marcado explícito en código (`# INFO: [SHARED-CANDIDATE]` y `# TODO(shared-extraction):`) sobre los componentes de `domain` e `infrastructure` reutilizables por los futuros proyectos `proj-02` a `proj-04`.
3. **Contrato DX Agnóstico en `Makefile` (`make stack/{stage}`) y Discriminación de Aliases:**
   - Mapa mental agnóstico del ciclo de vida de datos (`stack/setup`, `stack/clean`, `stack/ingest`, `stack/transform`, `stack/export`, `stack/serve`, `stack/monitor`, `stack/check`, `stack/golden-path`) con soporte para **sub-targets** (`stack/export/excel`, `stack/export/html`, `stack/check/bdd`, etc.) y **parámetros** (`PROJECT`, `SEED`, `TXS`, `SAMPLE_SIZE`, `PORT`, `STRICT`, `FORMAT`, `SCOPE`).
   - Todos los **aliases de retrocompatibilidad** (`stack/sync`, `stack/generate`, `stack/reconcile`, `stack/excel`, `stack/rca`, `stack/guardrails`, `stack/test`) quedan estrictamente aislados y etiquetados con `# BACKWARD-COMPATIBILITY-ALIAS [DEPRECATION-CANDIDATE]` para poder discriminarlos y eventualmente removerlos en una versión futura.

---

## 2. Matriz de Decisiones Técnicas

| Dimensión | Decisión Acordada | Justificación |
| :--- | :--- | :--- |
| **Namespace del Paquete** | `projects/proj-01-reconciliation/src/reconciliation/{domain,application,infrastructure,interfaces}` | Aísla limpiamente las 4 capas hexagonales y elimina los antiguos scripts sueltos en `src/`. |
| **Candidatos a `shared/`** | Anotaciones `# INFO: [SHARED-CANDIDATE]` y `# TODO(shared-extraction):` | Permite evolucionar orgánicamente hacia una librería compartida cuando `proj-02..04` lo requieran sin sobre-ingeniería prematura. |
| **Capa CLI y `bin/`** | App `Typer` en `interfaces/cli/app.py` + `container.py` + scripts en `projects/proj-01-reconciliation/bin/` | Desacopla el parseo de argumentos y el ensamblado de dependencias de la lógica de aplicación. |
| **Taxonomía `Makefile`** | Targets agnósticos `make stack/{setup,clean,ingest,transform,export,serve,monitor,check,golden-path}` + sub-targets | Proporciona un mapa mental uniforme para los 4 proyectos del monorepo sin acoplar nombres de comandos a tecnologías puntuales. |
| **Aliases de Compatibilidad** | Marcados explícitamente como `BACKWARD-COMPATIBILITY-ALIAS [DEPRECATION-CANDIDATE]` en código, ayuda CLI/Make y docs | Facilita su identificación inmediata para futura depreciación o remoción sin ambigüedad. |

---

## 3. Checklist de Implementación Paso a Paso

### 3.1 Fase 1 — Capa Hexagonal (`src/reconciliation/`)
- [x] **Implementar Capa `domain/` (cero dependencias externas):**
  - [x] `domain/value_objects.py`: `Currency`, `Money` (*Minor Currency Units*), `AuditStatus`, `ActionRequired`, `SeverityLevel`, `OverallHealthStatus` (con marcas `# INFO: [SHARED-CANDIDATE]`).
  - [x] `domain/entities.py`: `LedgerEntry`, `PayPalStatementRow`, `WiseStatementRow`, `ReconciliationGroundTruth`, `ReconciliationMatch`, `AlertChannelsConfig`, `FinOpsThresholds`, `RuleEvaluation`, `GuardrailReport`.
  - [x] `domain/events.py`: `DomainEvent`, `ReconciliationCompletedEvent`, `SLABreachDetectedEvent`.
  - [x] `domain/services.py`: `classify_audit_movement()` y evaluación pura de reglas FinOps SLA.
- [x] **Implementar Capa `application/` (Use Cases, Commands, Queries & Ports):**
  - [x] `application/ports/`: `LedgerRepositoryPort`, `StatementProviderPort`, `ReconciliationStoragePort`, `ReconciliationEnginePort`, `SyntheticGeneratorPort`, `AuditWorkbookExporterPort`, `AlertNotifierPort`.
  - [x] `application/commands/`: `GenerateSyntheticDataCommand`, `RunReconciliationCommand`, `ExportExcelAuditCommand`, `EvaluateFinOpsGuardrailsCommand` y sus respectivos Handlers.
  - [x] `application/queries/`: `GetReconciliationSummaryQuery` y `GetRCAAnalyticsQuery` con sus Handlers.
- [x] **Implementar Capa `infrastructure/` (Adaptadores Secundarios):**
  - [x] `infrastructure/persistence/duckdb_adapter.py`: `DuckDBAdapter` (con `# INFO: [SHARED-CANDIDATE]`).
  - [x] `infrastructure/persistence/parquet_storage_adapter.py`: `ParquetStorageAdapter` (con `# INFO: [SHARED-CANDIDATE]`).
  - [x] `infrastructure/generators/synthetic_generator_adapter.py`: `SyntheticDataGeneratorAdapter`.
  - [x] `infrastructure/exporters/openpyxl_excel_adapter.py`: `OpenPyXLAuditExporterAdapter`.
  - [x] `infrastructure/notifications/webhook_notifier_adapter.py`: `MultiChannelWebhookAdapter` para Slack Block Kit, Teams Adaptive Cards y WhatsApp Cloud API (con `# INFO: [SHARED-CANDIDATE]`).
  - [x] `infrastructure/notifications/rich_console_adapter.py`: `RichConsoleAdapter` (con `# INFO: [SHARED-CANDIDATE]`).
- [x] **Implementar Capa `interfaces/cli/` (Adaptadores Primarios & DI):**
  - [x] `interfaces/cli/container.py`: `ReconciliationContainer` (inyección de dependencias).
  - [x] `interfaces/cli/app.py`: CLI `Typer` con subcomandos parametrizables.
- [x] **Limpiar scripts legacy en `src/`:**
  - [x] Eliminar `src/run_sql_reconciliation.py`, `src/generate_excel_audit.py` y `src/finops_guardrails.py`.
  - [x] Registrar configuración de paths en `pyproject.toml`.

### 3.2 Fase 2 — Directorio `bin/` y `Makefile` Agnóstico (Raíz + Proyecto 01)
- [x] **Crear ejecutables en `projects/proj-01-reconciliation/bin/`:**
  - [x] `bin/reconcile-cli`, `bin/ingest`, `bin/transform`, `bin/export`, `bin/serve`, `bin/monitor` con permisos de ejecución (`chmod +x`).
- [x] **Crear `projects/proj-01-reconciliation/Makefile` y `Makefile` raíz:**
  - [x] Implementar los 9 targets canónicos agnósticos (`stack/setup`, `stack/clean`, `stack/ingest`, `stack/transform`, `stack/export`, `stack/serve`, `stack/monitor`, `stack/check`, `stack/golden-path`) y sus sub-targets (`stack/export/excel`, `stack/export/html`, `stack/check/unit`, `stack/check/integration`, `stack/check/bdd`, `stack/check/lint`, `stack/check/format`).
  - [x] Aislar y etiquetar explícitamente los aliases de retrocompatibilidad (`stack/sync`, `stack/generate`, `stack/reconcile`, `stack/excel`, `stack/rca`, `stack/guardrails`, `stack/test`) con comentarios `# BACKWARD-COMPATIBILITY-ALIAS [DEPRECATION-CANDIDATE]` y aviso en consola al ejecutarse.

### 3.3 Fase 3 — Actualización de Consumidores (`notebooks/reconciliation_rca.py` y `tests/`)
- [x] **Actualizar `notebooks/reconciliation_rca.py`:** Consumir el contenedor/consultas de `reconciliation` sin dependencias de scripts legacy y re-exportar `deliverables/showcase/rca_dashboard.html`.
- [x] **Actualizar y ampliar la Pirámide de Pruebas (`projects/proj-01-reconciliation/tests/`):**
  - [x] Actualizar imports en `test_bdd_anomalies.py`, `test_excel_audit.py`, `test_finops_guardrails.py`, `test_reconciliation_smoke.py` y `test_sql_reconciliation.py` hacia `reconciliation.*`.
  - [x] Agregar pruebas unitarias y de integración para la arquitectura hexagonal y las consultas de aplicación.

### 3.4 Fase 4 — Sincronización Documental y `TREE.txt`
- [x] **Documentación del Proyecto 01:** Crear [`projects/proj-01-reconciliation/docs/006-hexagonal-architecture-cli-and-dx-guide.md`](../../projects/proj-01-reconciliation/docs/006-hexagonal-architecture-cli-and-dx-guide.md).
- [x] **Actualizar Guías e Índices:** Actualizar `README.md`, `docs/README.md`, `projects/proj-01-reconciliation/README.md`, `projects/proj-01-reconciliation/docs/README.md`, `projects/proj-01-reconciliation/docs/001-walkthrough.md` y `TREE.txt`.

### 3.5 Fase 5 — Verificación Integral y Quality Gate
- [x] **Validar `make stack/check` y `make stack/golden-path`:** Confirmar 0 errores en `ruff check .`, `ruff format --check .` y 100% de los tests en verde en `pytest`.