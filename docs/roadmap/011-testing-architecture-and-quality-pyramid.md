# 011 - Testing Strategy & Quality Pyramid de 4 Niveles 🧪🏛️

---

## 1. Visión y Objetivos

Este roadmap formaliza la arquitectura completa de la capa de pruebas automatizadas del **Proyecto 01 (`projects/proj-01-reconciliation`)**, elevando la suite existente a una **Pirámide de Testing de 4 Niveles** que sirve como patrón de referencia y benchmark para proyectos de **Data Engineering, Analytics Engineering, Machine Learning y FinOps**:

1. **Pirámide Modular de 4 Niveles Físicos:**
   - `tests/unit/`: Lógica pura de dominio sin I/O, Value Objects (`Money`, `Currency`), aritmética de céntimos enteros (*Minor Currency Units*), generadores sintéticos y evaluadores de reglas SLA en memoria.
   - `tests/integration/`: Contratos de persistencia y adaptadores de infraestructura (DuckDB OLAP in-memory, almacenamiento Parquet, exportador OpenPyXL con fórmulas contables vivas y adaptadores de webhook).
   - `tests/acceptance/`: Especificaciones de comportamiento escritas en Gherkin (`.feature`) con `pytest-bdd` como **Living Documentation** entre contadores/auditores y el motor analítico.
   - `tests/e2e/`: Pruebas de caja negra por subproceso sobre los entrypoints reales de `bin/` (`ingest`, `transform`, `monitor`, `export`, `reconcile-cli`) en directorios temporales aislados (`tmp_path`).
2. **Suite BDD Exhaustiva de 4 Features de Negocio:**
   - `01_multi_provider_ingestion_and_normalization.feature`
   - `02_anomaly_detection_rules.feature`
   - `03_finops_sla_guardrails.feature`
   - `04_excel_audit_reporting.feature`
3. **Reporter de Consola Rich Actualizado en `conftest.py`:**
   - Desglose formal de los 4 niveles con tiempos individuales de ejecución, recuento de tests, veredicto global y estado de los 4 contratos Gherkin.
4. **Sub-targets Canónicos en `Makefile`:**
   - `make stack/test`, `make stack/test/unit`, `make stack/test/integration`, `make stack/test/acceptance`, `make stack/test/e2e`.
5. **Guía Metodológica de Referencia (`docs/007-testing-strategy-and-quality-pyramid.md`):**
   - Comparativa profunda entre testing de software clásico vs. Data & ML (Data Contracts, Schema Drift, Golden Truths).
   - Benchmark con herramientas de la industria (*Great Expectations, dbt tests, AWS Deequ, Evidently AI* vs. *DuckDB + Pytest-BDD*).

---

## 2. Checklist de Implementación Paso a Paso

### 2.1 Fase 1 — Reorganización Física de la Carpeta `tests/`
- [x] Crear estructura de subdirectorios: `tests/unit/`, `tests/integration/`, `tests/acceptance/features/`, `tests/e2e/`.
- [x] Crear archivos `__init__.py` correspondientes para asegurar empaquetado y resolución de imports.
- [x] Mover y especializar pruebas unitarias (`test_reconciliation_smoke.py`, `test_domain_money.py`, `test_finops_guardrails_unit.py`).
- [x] Mover y especializar pruebas de integración (`test_sql_reconciliation.py`, `test_excel_audit.py`, `test_finops_guardrails_integration.py`).
- [x] Reubicar feature y step definitions existentes en `tests/acceptance/`.
- [x] Actualizar markers y rutas en `pyproject.toml`.
- [x] Verificar que las pruebas existentes continúen pasando en verde tras la reorganización física.

### 2.2 Fase 2 — Suite BDD Exhaustiva de 4 Features Gherkin (`tests/acceptance/`)
- [x] Redactar `01_multi_provider_ingestion_and_normalization.feature` (normalización de contratos Wise, PayPal y Core Ledger en céntimos).
- [x] Expandir `02_anomaly_detection_rules.feature` con los 6 escenarios canónicos y acciones de auditoría.
- [x] Redactar `03_finops_sla_guardrails.feature` (evaluación de umbrales declarativos, severidad de incidentes y webhooks).
- [x] Redactar `04_excel_audit_reporting.feature` (fórmulas vivas de cruce, hojas del modelo y formato condicional).
- [x] Implementar step definitions modulares y reutilizables en `tests/acceptance/test_acceptance_specs.py`.
- [x] Verificar paso al 100% en verde de la suite de aceptación (`pytest -m bdd`).

### 2.3 Fase 3 — Suite End-to-End (E2E) por Subproceso (`tests/e2e/`)
- [x] Crear `tests/e2e/test_cli_pipeline_e2e.py`.
- [x] Implementar test E2E de pipeline completo (`bin/ingest` -> `bin/transform` -> `bin/monitor` -> `bin/export`) contra `tmp_path`.
- [x] Validar códigos de salida (exit codes 0 y 1), salida formateada en consola y generación de Parquet, Excel, HTML y JSON de incidentes.
- [x] Implementar test E2E de CLI maestro (`bin/reconcile-cli --help` y comandos subordinados).

### 2.4 Fase 4 — Actualización del Reporter Rich y Sub-targets del `Makefile`
- [x] Actualizar el hook `pytest_terminal_summary` en `tests/conftest.py` para reportar las 4 capas de la pirámide y el desglose de los 4 features Gherkin.
- [x] Agregar sub-targets al `Makefile` del Proyecto 01 (`stack/test`, `stack/test/unit`, `stack/test/integration`, `stack/test/acceptance`, `stack/test/e2e`).
- [x] Agregar sub-targets correspondientes al `Makefile` raíz del monorepo.
- [x] Probar la ejecución independiente de cada target.

### 2.5 Fase 5 — Guía Canónica de Testing en Data & ML y Documentación del Proyecto
- [x] Redactar `projects/proj-01-reconciliation/docs/007-testing-strategy-and-quality-pyramid.md` con teoría, comparativa de software vs. data, benchmark de herramientas de la industria y guía de la pirámide.
- [x] Actualizar `projects/proj-01-reconciliation/README.md` (Sección de Testing & Quality Pyramid con diagrama y comandos).
- [x] Actualizar `docs/README.md` con el enlace al documento 007.
- [x] Regenerar `projects/proj-01-reconciliation/TREE.txt` y actualizar `TREE.txt` raíz.

### 2.6 Fase 6 — Quality Gate, Verificación Integral y Git Push
- [x] Ejecutar `make stack/check` (Ruff linter, Ruff format y suite completa de tests).
- [x] Actualizar el artefacto `walkthrough.md` con la nueva arquitectura de testing.
- [x] Confirmar cambios con commit semántico y sincronizar con `origin/feat/proj-01-reconciliation-engine`.
