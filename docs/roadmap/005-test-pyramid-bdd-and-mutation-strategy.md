# 005 - Pirámide de Testing, BDD con Gherkin y Estrategia de Mutation Testing (Proyecto 01)

---

## 1. Visión y Objetivos

Este plan formaliza la arquitectura de testing por capas, la especificación en lenguaje ubicuo mediante BDD (Gherkin), el reportero visual amigable para terminales y la estrategia de calidad avanzada con pruebas de mutantes para el **Proyecto 01 (Conciliación Financiera)**:

1. **Pirámide de Testing por Markers:** Agrupación funcional y semántica de pruebas mediante tags de Pytest (`@pytest.mark.unit`, `@pytest.mark.integration`, `@pytest.mark.bdd`).
2. **Especificación en Lenguaje Ubicuo (BDD):** Adopción de `pytest-bdd` con un enfoque gradual centrado en formalizar las reglas y umbrales de las 5 anomalías financieras (`EXACT_MATCH`, `FEE_DRIFT`, `FX_SLIPPAGE`, `SETTLEMENT_LAG`, `ORPHAN_LEDGER`).
3. **Reportero Terminal Human-Friendly:** Extensión de `conftest.py` con `rich` para mostrar un cuadro de mando ejecutivo post-ejecución con desglose por capas y features verificadas.
4. **Mutation Testing en 2 Niveles:** Estrategia automatizada para medir la resiliencia de la suite con `mutmut`:
   - **Nivel 1 (PRs a `development`):** Mutación acotada al motor crítico (`run_sql_reconciliation.py` y `generate_excel_audit.py`) con umbral mínimo de kill-score >75%.
   - **Nivel 2 (Merge a `main` / Release):** Mutación exhaustiva sobre todo el proyecto.
5. **Planificación de Data Contracts (Pydantic v2):** Documentación del roadmap para la posterior migración de dataclasses hacia contratos tipados estrictos.

---

## 2. Matriz de Decisiones Técnicas

| Dimensión | Decisión Acordada | Justificación |
| :--- | :--- | :--- |
| **Organización de Capas** | Agrupación funcional con **Pytest Markers** (`unit`, `integration`, `bdd`). | Permite filtrar ejecuciones granulares (`pytest -m bdd`) sin reestructurar destructivamente el directorio de tests. |
| **Framework BDD** | **`pytest-bdd`** (`uv add --dev pytest-bdd`). | Integración nativa con `pytest`, fixtures compartidas y ejecución transparente en CI. |
| **Alcance BDD Inicial** | **Enfoque Gradual:** `anomaly_detection_rules.feature`. | Modela inmediatamente las reglas de negocio más complejas y de mayor valor para compliance y finanzas. |
| **Ubicación de Archivos BDD** | `tests/features/*.feature` y `tests/test_bdd_anomalies.py`. | Separa el documento vivo en Gherkin del pegamento técnico en Python. |
| **Formato de Salida** | Reportero visual con **`rich`** en `conftest.py`. | Mejora sustancial de la legibilidad en terminal tanto para desarrolladores como para demostraciones ejecutivas. |
| **Mutation Testing** | **2 Niveles:** Acotada en `development` vs Exhaustiva en `main`. | Equilibrio óptimo entre velocidad de CI en el ciclo diario y rigor matemático en entregas a producción. |
| **Pydantic v2** | Documentado en Roadmap para próxima iteración. | Preserva la estabilidad actual y programa la evolución hacia Data Contracts formales. |

---

## 3. Checklist de Implementación Paso a Paso

### 3.1 Infraestructura de Testing y Dependencias
- [x] **Instalar `pytest-bdd`:** Añadir como dependencia de desarrollo (`uv add --dev pytest-bdd`).
- [x] **Registrar Markers en `pyproject.toml`:**
  - `unit`: Pruebas unitarias aisladas de generadores y funciones puras.
  - `integration`: Pruebas de integración con DuckDB, archivos Parquet y OpenPyXL.
  - `bdd`: Especificaciones de comportamiento y lenguaje ubicuo en Gherkin.
  - `reconciliation`: Pruebas de dominio contable y financiero.
  - `e2e`: Pruebas de ciclo de vida completo de datos.

### 3.2 Especificación BDD en Gherkin (`anomaly_detection_rules.feature`)
- [x] **Crear directorio de features:** `projects/proj-01-reconciliation/tests/features/`.
- [x] **Escribir especificación Gherkin:** `projects/proj-01-reconciliation/tests/features/anomaly_detection_rules.feature` con:
  - Descripción de feature y rol de usuario (analista de finanzas).
  - Escenario outline con tabla de ejemplos parametrizados cubriendo las 5 anomalías y transacciones cuadradas.

### 3.3 Implementación de Step Definitions (`test_bdd_anomalies.py`)
- [x] **Crear archivo de steps:** `projects/proj-01-reconciliation/tests/test_bdd_anomalies.py`.
- [x] **Implementar steps de Gherkin:**
  - `@given`: Configuración de datos del Core Ledger y extractos de pasarelas.
  - `@when`: Ejecución del motor analítico de cruce.
  - `@then`: Verificación del `audit_status` esperado y `action_required`.
- [x] **Asignar marcador:** `@pytest.mark.bdd`.

### 3.4 Etiquetado de Capas en Tests Existentes
- [x] **Marcar tests unitarios:** `@pytest.mark.unit` en `shared/tests/test_reconciliation_generator.py` y `projects/proj-01-reconciliation/tests/test_reconciliation_smoke.py`.
- [x] **Marcar tests de integración:** `@pytest.mark.integration` en `projects/proj-01-reconciliation/tests/test_sql_reconciliation.py` y `projects/proj-01-reconciliation/tests/test_excel_audit.py`.

### 3.5 Reportero Visual Human-Friendly (`conftest.py`)
- [x] **Implementar hook de resumen:** Agregar `pytest_terminal_summary` en `projects/proj-01-reconciliation/tests/conftest.py`.
- [x] **Diseñar tabla ejecutiva con Rich:**
  - Resumen por capas de la pirámide (Unit, Integration, BDD).
  - Desglose de features BDD verificadas.
  - Duración total y estado de salud de la suite.

### 3.6 Estrategia de Mutation Testing (`mutmut`)
- [x] **Documentar configuración de `mutmut`:**
  - Archivo de configuración en `pyproject.toml` (`[tool.mutmut]`).
  - Definición de rutas mutadas críticas: `projects/proj-01-reconciliation/src/run_sql_reconciliation.py` y `generate_excel_audit.py`.
  - Definición de umbrales de score: meta >75% mutants killed en CI.
- [x] **Diseñar workflow de GitHub Actions:** Pasos de ejecución condicionada según rama destino (`development` vs `main`) en `.github/workflows/ci.yml`.

### 3.7 Validación, Sincronización y Documentación
- [x] **Ejecutar suite completa:** `uv run pytest -v` verificando el reportero Rich.
- [x] **Ejecutar filtros por marker:** `uv run pytest -m bdd -v`, `uv run pytest -m unit -v` y `uv run pytest -m integration -v`.
- [x] **Validar linter y formato:** `uv run ruff check .` y `uv run ruff format --check .`.
- [x] **Actualizar documentación:**
  - Enlazar este roadmap en `docs/README.md`.
  - Actualizar `projects/proj-01-reconciliation/docs/README.md` y `TREE.txt`.

---

## 4. Entregables Asociados

1. Roadmap Técnico: [`docs/roadmap/005-test-pyramid-bdd-and-mutation-strategy.md`](005-test-pyramid-bdd-and-mutation-strategy.md)
2. Especificación BDD: `projects/proj-01-reconciliation/tests/features/anomaly_detection_rules.feature`
3. Step Definitions: `projects/proj-01-reconciliation/tests/test_bdd_anomalies.py`
4. Reportero Terminal: `projects/proj-01-reconciliation/tests/conftest.py`
5. Configuración del Proyecto: `pyproject.toml`
