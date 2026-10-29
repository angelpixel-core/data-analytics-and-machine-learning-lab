# Roadmap 012: Refactorización y Modularización Vertical (Vertical Slice Architecture) de `src/reconciliation` 🏗️

Roadmap de ejecución para transformar el paquete `src/reconciliation` desde una arquitectura en capas monolítica hacia una **Arquitectura Modular Vertical por Componente (*Vertical Slice Architecture*)** con 4 componentes autónomos, un *Shared Kernel* transversal y garantía de *Zero Regression* en los 40 tests de la suite.

---

## 1. Topología y Componentes

- **`shared_kernel/`**: Value Objects y eventos transversales (`Money`, `Currency`, `AuditStatus`, `DomainEvent`).
- **`reconciliation_engine/`**: Ingestión sintética, motor relacional DuckDB OLAP, consultas de resumen contable y ranking de varianzas.
- **`finops_monitoring/`**: Evaluación de SLAs FinOps, cálculo de severidad y despacho de alertas multicanal.
- **`audit_reporting/`**: Adaptador OpenPyXL y compilación del libro interactivo Excel.
- **`rca_analytics/`**: Consultas forenses What-If y servidor reactivo Marimo encapsulado.
- **`interfaces/cli/`**: CLI Typer centralizada y contenedor de inyección de dependencias componiendo los 4 slices.

---

## 2. Fases de Ejecución

### 2.1 Fase 1 — Creación del Shared Kernel (`src/reconciliation/shared_kernel/`)
- [x] Crear directorio `src/reconciliation/shared_kernel/` y sus subcarpetas `domain/`.
- [x] Implementar `shared_kernel/domain/value_objects.py` con `Money`, `Currency`, `ProviderName`, `PaymentDirection`, `AuditStatus` y excepciones como `CurrencyMismatchError`.
- [x] Implementar `shared_kernel/domain/events.py` con la clase base inmutable `DomainEvent`.
- [x] Exponer re-exports convenientes en `shared_kernel/__init__.py` y `shared_kernel/domain/__init__.py`.
- [x] Verificar que no existan dependencias circulares ni acoplamientos con slices específicos.

### 2.2 Fase 2 — Implementación de los 4 Slices Verticales
- [x] **Slice 1 (`reconciliation_engine/`):**
  - [x] Crear `reconciliation_engine/domain/` (`entities.py`, `events.py`, `services.py`).
  - [x] Crear `reconciliation_engine/application/commands/` (`generate_synthetic_data.py`, `run_reconciliation.py`).
  - [x] Crear `reconciliation_engine/application/queries/` separando `summary_query.py` y `ranking_query.py`.
  - [x] Crear `reconciliation_engine/application/ports/` (`engines.py`, `generators.py`, `storage.py`).
  - [x] Crear `reconciliation_engine/infrastructure/` trasladando `generators/synthetic_generator_adapter.py`, `persistence/duckdb_adapter.py`, `parquet_storage_adapter.py` y `sql/reconcile_movements.sql`.
  - [x] Configurar re-exports en `reconciliation_engine/__init__.py`.
- [x] **Slice 2 (`finops_monitoring/`):**
  - [x] Crear `finops_monitoring/domain/` (`entities.py`, `value_objects.py`, `events.py`, `services.py`).
  - [x] Crear `finops_monitoring/application/commands/` (`evaluate_guardrails.py`).
  - [x] Crear `finops_monitoring/application/ports/` (`notifiers.py`).
  - [x] Crear `finops_monitoring/infrastructure/notifications/` (`rich_console_adapter.py`, `webhook_notifier_adapter.py`).
  - [x] Configurar re-exports en `finops_monitoring/__init__.py`.
- [x] **Slice 3 (`audit_reporting/`):**
  - [x] Crear `audit_reporting/application/commands/` (`export_excel_audit.py`).
  - [x] Crear `audit_reporting/application/ports/` (`excel_exporter.py`).
  - [x] Crear `audit_reporting/infrastructure/exporters/` (`openpyxl_excel_adapter.py`).
  - [x] Configurar re-exports en `audit_reporting/__init__.py`.
- [x] **Slice 4 (`rca_analytics/`):**
  - [x] Crear `rca_analytics/application/queries/` (`rca_analytics_query.py`).
  - [x] Reubicar `interfaces/web/marimo/` (`reconciliation_rca.py` y layouts) dentro de `rca_analytics/interfaces/web/marimo/`.
  - [x] Configurar re-exports en `rca_analytics/__init__.py`.

### 2.3 Fase 3 — Adaptación del Contenedor de Inyección y CLI Central
- [x] Actualizar `src/reconciliation/interfaces/cli/container.py` para componer los servicios desde los nuevos slices.
- [x] Actualizar `src/reconciliation/interfaces/cli/app.py` vinculando los comandos Typer con los nuevos handlers.
- [x] Actualizar los wrappers ejecutables en `bin/` (`ingest`, `transform`, `summary`, `ranking`, `export`, `serve`, `monitor`, `reconcile-cli`).

### 2.4 Fase 4 — Limpieza de Capas Horizontales Antiguas
- [x] Eliminar los directorios antiguos desocupados en `src/reconciliation/` (`domain/`, `application/`, `infrastructure/`).
- [x] Actualizar `src/reconciliation/__init__.py` para proveer la API pública consolidada del paquete.

### 2.5 Fase 5 — Adaptación de la Suite de Tests (Zero Regression)
- [x] Actualizar imports en `tests/unit/` (`test_domain_money.py`, `test_finops_guardrails_unit.py`, `test_reconciliation_smoke.py`).
- [x] Actualizar imports en `tests/integration/` (`test_sql_reconciliation.py`, `test_excel_audit.py`, `test_finops_guardrails_integration.py`).
- [x] Actualizar imports en `tests/acceptance/test_acceptance_specs.py`.
- [x] Actualizar imports en `tests/e2e/test_cli_pipeline_e2e.py`.
- [x] Ejecutar `make stack/test` y verificar que los 40 tests continúen pasando al 100% en verde.

### 2.6 Fase 6 — Quality Gate, Actualización Documental y Git Commit
- [x] Regenerar `projects/proj-01-reconciliation/TREE.txt` y root `TREE.txt`.
- [x] Actualizar referencias en `projects/proj-01-reconciliation/README.md` y `docs/006-architecture-and-solution-design.md`.
- [x] Ejecutar `make stack/check` (Ruff linter, Ruff format y pirámide de 40 tests).
- [x] Realizar commit semántico (`refactor(proj-01): modularize src into vertical slice architecture`) y sincronizar con `origin/feat/proj-01-reconciliation-engine`.
