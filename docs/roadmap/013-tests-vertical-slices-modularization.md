# Roadmap 013: Modularización de Tests por Vertical Slices 🧪

## 1. Contexto y Objetivos
- **Meta:** Reestructurar la suite de pruebas del Proyecto 01 (`projects/proj-01-reconciliation/tests`) bajo el patrón **"Pyramid Outer, Vertical Slice Inner"**.
- **Beneficios:**
  - Desacoplamiento de pruebas por capacidades de negocio (`shared_kernel`, `reconciliation_engine`, `finops_monitoring`, `audit_reporting`, `rca_analytics`).
  - Eliminación de archivos monolíticos (como `test_acceptance_specs.py` de 394 líneas, dividiéndolo en step definitions por feature).
  - Preservación 100% estricta de la compatibilidad con `Makefile` (`make test/unit`, `make test/integration`, `make test/acceptance`, `make test/e2e`), CI/CD y el reporte ejecutivo Rich en `conftest.py`.

---

## 2. Checklist de Fases

- [x] **Fase 1: Modularización de `tests/unit/`**
  - [x] Crear estructura de directorios:
    - `tests/unit/shared_kernel/`
    - `tests/unit/reconciliation_engine/`
    - `tests/unit/finops_monitoring/`
  - [x] Mover y renombrar `test_domain_money.py` a `tests/unit/shared_kernel/test_money_value_objects.py`.
  - [x] Mover y renombrar `test_reconciliation_smoke.py` a `tests/unit/reconciliation_engine/test_reconciliation_domain.py`.
  - [x] Mover y renombrar `test_finops_guardrails_unit.py` a `tests/unit/finops_monitoring/test_guardrail_rules.py`.
  - [x] Eliminar archivos viejos en la raíz de `tests/unit/` y crear sus `__init__.py`.
  - [x] Verificar que `make test/unit` ejecute y pase con éxito.

- [x] **Fase 2: Modularización de `tests/integration/`**
  - [x] Crear estructura de directorios:
    - `tests/integration/reconciliation_engine/`
    - `tests/integration/finops_monitoring/`
    - `tests/integration/audit_reporting/`
    - `tests/integration/rca_analytics/`
  - [x] Mover y renombrar `test_sql_reconciliation.py` a `tests/integration/reconciliation_engine/test_duckdb_sql_reconciliation.py`.
  - [x] Mover y renombrar `test_finops_guardrails_integration.py` a `tests/integration/finops_monitoring/test_guardrail_alerts_integration.py`.
  - [x] Mover y renombrar `test_excel_audit.py` a `tests/integration/audit_reporting/test_excel_audit.py`.
  - [x] Implementar `tests/integration/rca_analytics/test_rca_queries_integration.py` para validar `GetRCAAnalyticsHandler` con DuckDB.
  - [x] Eliminar archivos viejos en la raíz de `tests/integration/` y crear sus `__init__.py`.
  - [x] Verificar que `make test/integration` ejecute y pase con éxito.

- [x] **Fase 3: Desacoplamiento de `tests/acceptance/` en Step Definitions Modulares**
  - [x] Crear directorio `tests/acceptance/step_defs/`.
  - [x] Crear `tests/acceptance/step_defs/conftest.py` con el fixture `bdd_context`.
  - [x] Crear `test_01_ingestion_steps.py` vinculado a `01_multi_provider_ingestion_and_normalization.feature`.
  - [x] Crear `test_02_anomaly_steps.py` vinculado a `02_anomaly_detection_rules.feature`.
  - [x] Crear `test_03_finops_guardrails_steps.py` vinculado a `03_finops_sla_guardrails.feature`.
  - [x] Crear `test_04_excel_audit_steps.py` vinculado a `04_excel_audit_reporting.feature`.
  - [x] Eliminar el archivo monolítico `test_acceptance_specs.py`.
  - [x] Verificar que `make test/acceptance` ejecute los 18 escenarios BDD con 100% de éxito.

- [x] **Fase 4: Verificación Integral, Limpieza y Documentación**
  - [x] Ejecutar suite completa con `make test` y verificar reporte visual Rich.
  - [x] Ejecutar `make stack/check` (Ruff linter + formatter + pytest).
  - [x] Actualizar `TREE.txt` local y general del monorepo.
  - [x] Actualizar documentación en `docs/README.md`.
  - [x] Commit y sincronización git.