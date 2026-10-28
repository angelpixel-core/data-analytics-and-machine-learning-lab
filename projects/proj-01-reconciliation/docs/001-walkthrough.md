# Walkthrough / Golden Path: Proyecto 01 — Conciliación Financiera Multi-Fuente

**Dominio:** Fintech & Cross-border Payments  
**Stack Principal:** DuckDB, SQL (OLAP Window Functions), Python 3.11+, Polars, Parquet, Marimo, Altair, Pytest-BDD, Excel Avanzado  
**Audiencia:** Senior Backend Engineers, Analytics Engineers, Data Analysts & Auditors  

Esta guía documenta el **recorrido dorado (Golden Path)** en **14 pasos secuenciales e idempotentes** para clonar, configurar, limpiar ciclos previos, ejecutar, auditar visualmente y verificar de punta a punta el motor de conciliación, su modelo contable en Excel, el dashboard interactivo de Análisis de Causa Raíz (RCA), la pirámide de pruebas automatizadas y el sistema de monitoreo FinOps y alertas de umbrales (`finops_guardrails.py`).

---

## 🗺️ Índice Secuencial de Pasos

1. [Paso 1: Clonación del Repositorio y Configuración de Entorno con `uv`](#paso-1-clonación-del-repositorio-y-configuración-de-entorno-con-uv)
2. [Paso 2: Verificación de Integridad y Estándares con Linter y Smoke Tests](#paso-2-verificación-de-integridad-y-estándares-con-linter-y-smoke-tests)
3. [Paso 3: Limpieza de Ciclos Previos y Generación Determinista de Datasets Sintéticos (Minor Currency Units)](#paso-3-limpieza-de-ciclos-previos-y-generación-determinista-de-datasets-sintéticos-minor-currency-units)
4. [Paso 4: Validación Unitaria del Generador y Consistencia de Ground Truth](#paso-4-validación-unitaria-del-generador-y-consistencia-de-ground-truth)
5. [Paso 5: Ejecución del Motor Analítico DuckDB (CTEs & Window Functions)](#paso-5-ejecución-del-motor-analítico-duckdb-ctes--window-functions)
6. [Paso 6: Auditoría Interactiva y Exploración Ad-Hoc en DuckDB CLI](#paso-6-auditoría-interactiva-y-exploración-ad-hoc-en-duckdb-cli)
7. [Paso 7: Generación Automatizada del Modelo de Auditoría en Excel](#paso-7-generación-automatizada-del-modelo-de-auditoría-en-excel)
8. [Paso 8: Inspección y Validación Visual del Modelo en Excel](#paso-8-inspección-y-validación-visual-del-modelo-en-excel)
9. [Paso 9: Exploración Interactiva de Causa Raíz (RCA) en Marimo y DuckDB](#paso-9-exploración-interactiva-de-causa-raíz-rca-en-marimo-y-duckdb)
10. [Paso 10: Exportación Reproducible y Showcase del Dashboard Estático (`rca_dashboard.html`)](#paso-10-exportación-reproducible-y-showcase-del-dashboard-estático-rca_dashboardhtml)
11. [Paso 11: Validación de Reglas de Negocio con Especificaciones Ejecutables BDD (Gherkin)](#paso-11-validación-de-reglas-de-negocio-con-especificaciones-ejecutables-bdd-gherkin)
12. [Paso 12: Ejecución Integral de la Pirámide de Pruebas Automatizadas (18 Tests + Rich)](#paso-12-ejecución-integral-de-la-pirámide-de-pruebas-automatizadas-18-tests--rich)
13. [Paso 13: Auditoría de Entregables del Content Engine y Showcase (`deliverables/`)](#paso-13-auditoría-de-entregables-del-content-engine-y-showcase-deliverables)
14. [Paso 14: Monitoreo Proactivo FinOps, SLA Guardrails y Despacho de Alertas (`finops_guardrails.py`)](#paso-14-monitoreo-proactivo-finops-sla-guardrails-y-despacho-de-alertas-finops_guardrailspy)

---

### Paso 1: Clonación del Repositorio y Configuración de Entorno con `uv`

* **Objetivo Técnico:** Clonar el monorepo y crear un entorno virtual hermético y reproducible sincronizado con el lockfile oficial.
* **Comandos:**

  ```bash
  # 1. Clonar el repositorio
  git clone <url-del-repositorio>
  cd data-analytics-and-machine-learning-lab

  # 2. Sincronizar dependencias fijadas con uv
  uv sync

  # 3. Activar Git Hooks versionados (autofix en pre-commit y CI gate en pre-push)
  git config core.hooksPath .githooks
  ```

* **Bajo el capó:** `uv` lee el archivo `uv.lock` y `pyproject.toml`, crea el directorio `.venv/` aislado e instala las versiones exactas de las librerías analíticas (`duckdb`, `polars`, `openpyxl`, `marimo`, `altair`, `pytest`, `pytest-bdd`, `rich` y `ruff`) sin requerir compiladores locales ni interferir con la versión global de Python. A su vez, `git config core.hooksPath .githooks` enlaza los hooks del repositorio (`.githooks/pre-commit` y `.githooks/pre-push`) para auto-corregir con Ruff cualquier archivo antes de cada commit y ejecutar el linter, formatter y `pytest` antes de cada push.
* **Evidencia Visual:**
  ![Evidencia Paso 1 — Sincronización con uv](assets/walkthrough/step-01-uv-sync.png)

---

### Paso 2: Verificación de Integridad y Estándares con Linter y Smoke Tests

* **Objetivo Técnico:** Comprobar que el espacio de trabajo cumple con los estándares estrictos de estilo de código (PEP 8, longitud $\le 100$ caracteres) y ejecutar los tests preliminares de arquitectura.
* **Comandos:**

  ```bash
  # 1. Validar linter y formateador (o auto-reparar con --fix / ruff format .)
  uv run ruff check .
  uv run ruff format --check .

  # 2. Ejecutar smoke test de la capa shared
  uv run pytest shared/tests/test_shared_smoke.py -v
  ```

* **Bajo el capó:** Ruff analiza el AST completo de los módulos de Python en milisegundos comprobando imports no utilizados, convenciones de tipado estricto y formato canónico (idéntico al job `lint` en `.github/workflows/ci.yml`). Además, los hooks `.githooks/pre-commit` y `.githooks/pre-push` ejecutan automáticamente `uv run ruff check --fix` y `uv run ruff format` si detectan desvíos. Pytest comprueba que la estructura base de `shared/` (`generators`, `models`, `db`, `utils`) está inicializada correctamente.
* **Evidencia Visual (Linter + Smoke Test):**
  ![Evidencia Paso 2A — Ruff Check](assets/walkthrough/step-02a-ruff-check.png)
  ![Evidencia Paso 2B — Smoke Test](assets/walkthrough/step-02b-smoke-test.png)

---

### Paso 3: Limpieza de Ciclos Previos y Generación Determinista de Datasets Sintéticos (Minor Currency Units)

* **Objetivo Técnico:** Limpiar cualquier artefacto residual de corridas previas y producir 1,500 transacciones deterministas del libro contable interno (*Core Ledger*) y sus extractos correspondientes de *PayPal* y *Wise*, inyectando 6 anomalías de conciliación controladas.
* **Comandos:**

  ```bash
  # 1. (Opcional) Limpieza manual explícita de artefactos generados en ciclos anteriores
  rm -f projects/proj-01-reconciliation/data/raw/*.{csv,parquet} \
        projects/proj-01-reconciliation/data/processed/*.parquet

  # 2. Generar datasets sintéticos (incluye auto-limpieza integrada de data/raw/)
  uv run python shared/generators/reconciliation_generator.py

  # 3. Verificar los 8 archivos generados en data/raw/
  ls -lh projects/proj-01-reconciliation/data/raw/
  ```

* **Bajo el capó:**
  1. **Idempotencia y Limpieza Automática (`clean_previous=True`):** Antes de escribir nuevos datos, `export_reconciliation_datasets()` purga automáticamente cualquier archivo `.csv` o `.parquet` preexistente en `data/raw/` para evitar colisiones o datos huérfanos de ciclos anteriores.
  2. Fija la semilla aleatoria `seed=42` para garantizar 100% de reproducibilidad en cualquier máquina.
  3. Modela importes financieros exclusivamente como enteros en céntimos (`amount_cents: BIGINT`), erradicando los desvíos numéricos por redondeo de coma flotante IEEE 754.
  4. Proyecta cada transacción hacia extractos externos aplicando lógica de comisiones y desfases:
     * `EXACT_MATCH` (~70%): Liquidación exacta sin desvíos.
     * `SETTLEMENT_LAG` (~10%): Liquidación diferida entre 24 y 72 horas.
     * `FEE_DRIFT` (~8%): Deducción de comisiones imprevistas superando el umbral del 5.0%.
     * `FX_SLIPPAGE` (~7%): Variaciones en el tipo de cambio entre cotización y liquidación neta.
     * `ORPHAN_LEDGER` (~2.5%): Venta registrada internamente pero sin extracto bancario.
     * `ORPHAN_PROVIDER` (~2.5%): Cobro en pasarela sin registro contable interno.
  5. Exporta los datos crudos a `projects/proj-01-reconciliation/data/raw/` en formato dual (CSV y Parquet) junto con `reconciliation_ground_truth.parquet`.
* **Evidencia Visual (Ejecución del Generador + Archivos en Disco):**
  ![Evidencia Paso 3A — Ejecución del Generador](assets/walkthrough/step-03a-generator-run.png)
  ![Evidencia Paso 3B — Archivos en data/raw/](assets/walkthrough/step-03b-raw-files-tree.png)

---

### Paso 4: Validación Unitaria del Generador y Consistencia de Ground Truth

* **Objetivo Técnico:** Verificar estadísticamente que las distribuciones de anomalías, la ausencia de nulos críticos y los contratos de datos Polars cumplen los requerimientos.
* **Comando:**

  ```bash
  uv run pytest shared/tests/test_reconciliation_generator.py -v
  ```

* **Bajo el capó:** Pytest ejecuta 3 pruebas unitarias aisladas (`@pytest.mark.unit`):
  * `test_generator_reproducibility`: Valida que dos ejecuciones sucesivas con la misma semilla produzcan dataframes idénticos bit a bit.
  * `test_generator_output_schemas`: Inspecciona las columnas y dtypes de Polars (`Int64`, `String`, `Datetime`).
  * `test_ground_truth_distribution`: Verifica que las 6 clases de anomalía se encuentren dentro de las tolerancias porcentuales configuradas.
* **Evidencia Visual:**
  ![Evidencia Paso 4 — Tests Unitarios del Generador](assets/walkthrough/step-04-generator-unit-tests.png)

---

### Paso 5: Ejecución del Motor Analítico DuckDB (CTEs & Window Functions)

* **Objetivo Técnico:** Ejecutar el pipeline de conciliación analítica en memoria procesando los archivos Parquet directamente y contrastar los resultados clasificados contra la verdad fundamental (*Ground Truth*).
* **Comando:**

  ```bash
  uv run python projects/proj-01-reconciliation/src/run_sql_reconciliation.py
  ```

* **Bajo el capó:**
  1. DuckDB inicializa un contexto OLAP en memoria (`:memory:`) sin necesidad de levantar un servidor externo.
  2. Ejecuta la consulta declarativa `projects/proj-01-reconciliation/sql/reconcile_movements.sql`:
     * **CTEs de Normalización:** Estandariza esquemas dispares de PayPal y Wise bajo una interfaz unificada.
     * **`FULL OUTER JOIN`:** Realiza un pareo bidireccional sobre `transaction_reference`, aislando transacciones huérfanas en ambos extremos.
     * **Clasificador Multicondicional:** Aplica las reglas de negocio para catalogar cada movimiento en una de las 6 categorías.
     * **Window Functions:** Calcula en una sola pasada:
       * `SUM(gross_variance_cents) OVER (PARTITION BY currency ORDER BY event_timestamp)`: Varianza acumulada histórica por divisa (*running total*).
       * `SUM(...) OVER (PARTITION BY provider)`: Conteo acumulado de incidencias por pasarela.
       * `DENSE_RANK() OVER (PARTITION BY currency ORDER BY ABS(gross_variance_cents) DESC)`: Priorización y ranking de desvíos críticos.
  3. Limpia cualquier `.parquet` previo en `data/processed/` y escribe `reconciled_movements.parquet`.
  4. Compara fila por fila `audit_status` vs `reconciliation_ground_truth.parquet`, logrando **1500/1500 (100.00% coincidencia)**.
* **Evidencia Visual:**
  ![Evidencia Paso 5 — Ejecución DuckDB vs Ground Truth](assets/walkthrough/step-05-duckdb-reconciliation-run.png)

---

### Paso 6: Auditoría Interactiva y Exploración Ad-Hoc en DuckDB CLI

* **Objetivo Técnico:** Realizar consultas interactivas ad-hoc sobre el archivo Parquet procesado para analizar la distribución agregada de varianzas monetarias y el ranking de severidad calculado con Window Functions.
* **Comandos:**

  ```bash
  # 1. Distribución agregada por estado de auditoría
  uv run python -c "
  import duckdb
  duckdb.sql('''
  SELECT
      audit_status,
      COUNT(*) AS record_count,
      ROUND(SUM(gross_variance_cents) / 100.0, 2) AS total_variance_usd
  FROM read_parquet('projects/proj-01-reconciliation/data/processed/reconciled_movements.parquet')
  GROUP BY audit_status
  ORDER BY record_count DESC
  ''').show()
  "

  # 2. Inspección de Window Functions: Top 2 mayores desvíos por divisa (DENSE_RANK)
  uv run python -c "
  import duckdb
  duckdb.sql('''
  SELECT
      transaction_reference, provider, currency, audit_status,
      ROUND(gross_variance_cents / 100.0, 2) AS variance_usd,
      ROUND(running_variance_by_currency_cents / 100.0, 2) AS running_var_usd,
      variance_rank_in_currency
  FROM read_parquet('projects/proj-01-reconciliation/data/processed/reconciled_movements.parquet')
  WHERE variance_rank_in_currency <= 2
  ORDER BY currency, variance_rank_in_currency
  LIMIT 8
  ''').show()
  "
  ```

  > ℹ️ El paquete Python `duckdb` no incluye el ejecutable CLI independiente; por eso se invoca desde Python con `uv run python -c`. Alternativa: `brew install duckdb` y usar `duckdb -c "..."`.
* **Bajo el capó:** DuckDB aprovecha su motor de ejecución vectorizado y *projection pushdown* para leer únicamente las columnas requeridas del archivo Parquet en disco, agregando métricas en milisegundos y renderizando tablas ASCII formateadas en consola.
* **Evidencia Visual (Desglose por Estado + Ranking con Window Functions):**
  ![Evidencia Paso 6A — Desglose por Estado en DuckDB](assets/walkthrough/step-06a-duckdb-status-breakdown.png)
  ![Evidencia Paso 6B — Ranking Window Functions en DuckDB](assets/walkthrough/step-06b-duckdb-window-ranking.png)

---

### Paso 7: Generación Automatizada del Modelo de Auditoría en Excel

* **Objetivo Técnico:** Construir programáticamente el libro `.xlsx` interactivo para equipos de finanzas y operaciones, inyectando fórmulas vivas, tarjetas KPI y formato condicional semafórico.
* **Comando:**

  ```bash
  uv run python projects/proj-01-reconciliation/src/generate_excel_audit.py
  ```

* **Bajo el capó:**
  1. Carga una muestra representativa de 100 transacciones con Polars.
  2. Utiliza `openpyxl` para construir y sobrescribir dos pestañas en `deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx`:
     * `Executive Summary`: 5 tarjetas KPI superiores con fórmulas dinámicas (`COUNTA`, `COUNTIF`, `SUM`) y la tabla de resumen `Audit Status Breakdown` con `SUMIF`.
     * `Ledger Reconciliation`: Matriz detallada con fórmulas vivas de cruce (`H + I` para neto de proveedor, `E - H` para varianza) y fórmula anidada `IF` para cálculo reactivo del estado de auditoría.
  3. Aplica estilos tipográficos institucionales (Navy `#1F4E79`, formato contable `$#,##0.00;($#,##0.00);"-"`) y reglas de formato condicional semafórico.
* **Evidencia Visual:**
  ![Evidencia Paso 7 — Generación del Modelo Excel](assets/walkthrough/step-07-excel-generator-run.png)

---

### Paso 8: Inspección y Validación Visual del Modelo en Excel

* **Objetivo Técnico:** Abrir y verificar visualmente en la aplicación de hoja de cálculo la reactividad de las fórmulas, la integridad de las tarjetas KPI y el semáforo de auditoría en ambas pestañas.
* **Comando:**

  ```bash
  open projects/proj-01-reconciliation/deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx
  ```

* **Bajo el capó:** El motor de cálculo de Microsoft Excel evalúa dinámicamente las fórmulas vivas:
  * Celda **B5** (`Total Core Ledger Records`): `=COUNTA('Ledger Reconciliation'!A4:A103)` $\rightarrow$ evalúa a `100`.
  * Celda **C5** (`Matched Records`): `=COUNTIF('Ledger Reconciliation'!L4:L103, "EXACT_MATCH")` $\rightarrow$ evalúa a `61`.
  * Celda **D5** (`Discrepancy / Orphan Count`): `=B5-C5` $\rightarrow$ evalúa a `39` discrepancias.
  * Celda **E5** (`Net Ledger Cash Movement`): `=SUM('Ledger Reconciliation'!E4:E103)` $\rightarrow$ flujo neto de efectivo, resaltado con fondo rosa pastel (`#FCE8E6`) y texto carmesí (`#C00000`) cuando representa salida neta de caja.
  * Celda **F5** (`Net Reconciliation Variance`): `=SUM('Ledger Reconciliation'!K4:K103)` $\rightarrow$ varianza total acumulada entre el Ledger y las pasarelas.
  > 📘 Para una explicación detallada de cada columna (A–M), convenciones contables y playbooks de acción, consulta la [Guía del Modelo de Auditoría en Excel](002-excel-audit-guide.md) y el documento de [Preguntas de Negocio e Insights para el CFO](003-cfo-business-questions-and-insights.md).
* **Evidencia Visual (Pestaña 1: Executive Summary + Pestaña 2: Ledger Reconciliation):**
  ![Evidencia Paso 8A — Pestaña Executive Summary en Excel](assets/walkthrough/step-08a-excel-executive-summary.png)
  ![Evidencia Paso 8B — Pestaña Ledger Reconciliation en Excel](assets/walkthrough/step-08b-excel-ledger-reconciliation.png)

---

### Paso 9: Exploración Interactiva de Causa Raíz (RCA) en Marimo y DuckDB

* **Objetivo Técnico:** Levantar la aplicación analítica interactiva de **Análisis de Causa Raíz (RCA)** construida con **Marimo**, **DuckDB** y **Altair** para filtrar dinámicamente por proveedor, divisa, estado de auditoría y umbral de varianza ("What-If").
* **Comandos:**

  ```bash
  # Modo edición interactiva (exploración de celdas y SQL)
  uv run marimo edit projects/proj-01-reconciliation/notebooks/reconciliation_rca.py

  # Alternativa: Modo dashboard de solo lectura (ideal para demos ejecutivas)
  uv run marimo run projects/proj-01-reconciliation/notebooks/reconciliation_rca.py
  ```

* **Bajo el capó:**
  1. Marimo construye un grafo acíclico dirigido (DAG) de **20 celdas reactivas** en Python puro (`notebooks/reconciliation_rca.py`).
  2. Al cambiar cualquiera de los 4 controles interactivos (`provider_dropdown`, `currency_dropdown`, `status_dropdown`, `variance_slider`), DuckDB re-ejecuta en milisegundos las consultas SQL parametrizadas sobre `reconciled_movements.parquet`.
  3. Recalcula en tiempo real las **6 tarjetas KPI ejecutivas**: *Registros Seleccionados*, *Tasa STP Reactiva*, *Anomalías / Discrepancias*, *Varianza Neta Filtrada*, *Máxima Exposición Individual* y *Anomalía Dominante*.
  > 📘 Consulta la [Guía de Uso del Dashboard RCA Interactivo](004-rca-dashboard-usage-guide.md) para el flujo completo de investigación en 5 pasos.
* **Evidencia Visual (Servidor Marimo + Controles y Tarjetas KPI Reactivas):**
  ![Evidencia Paso 9A — Servidor Reactivo Marimo](assets/walkthrough/step-09a-marimo-server-cli.png)
  ![Evidencia Paso 9B — Controles Interactivos y 6 KPI Cards del Dashboard RCA](assets/walkthrough/step-09b-rca-kpi-and-filters.png)

---

### Paso 10: Exportación Reproducible y Showcase del Dashboard Estático (`rca_dashboard.html`)

* **Objetivo Técnico:** Exportar el notebook de Marimo como un artefacto web estático autocontenido (`deliverables/showcase/rca_dashboard.html`) para el portafolio y auditar sus 4 módulos gráficos de causa raíz.
* **Comandos:**

  ```bash
  # 1. Exportar el notebook a HTML estático sobrescribiendo cualquier versión previa (-f)
  uv run python -m marimo export html \
    projects/proj-01-reconciliation/notebooks/reconciliation_rca.py \
    -o projects/proj-01-reconciliation/deliverables/showcase/rca_dashboard.html \
    --no-include-code -f

  # 2. Abrir el reporte interactivo en el navegador predeterminado
  open projects/proj-01-reconciliation/deliverables/showcase/rca_dashboard.html
  ```

* **Bajo el capó:**
  1. El comando `marimo export html ... -f` ejecuta de principio a fin las 20 celdas del notebook validando que no existan excepciones, empaqueta las especificaciones interactivas Vega-Lite de **Altair** y sobrescribe limpiamente `deliverables/showcase/rca_dashboard.html` (~3 MB).
  2. El reporte incluye los **4 Módulos Analíticos de Causa Raíz**:
     * **Módulo 1 (`FX_SLIPPAGE`):** Dispersión de tasas implícitas y fuga cambiaria agregada por par de divisas y pasarela.
     * **Módulo 2 (`FEE_DRIFT`):** Histograma de comisión porcentual efectiva frente a la línea roja del umbral contractual del **5.0%**.
     * **Módulo 3 (`SETTLEMENT_LAG`):** Distribución horaria de retrasos de liquidación (ventana de 24h a 72h).
     * **Módulo 4 (`ORPHAN_LEDGER` / `ORPHAN_PROVIDER`):** Serie temporal y proporción de eventos huérfanos por pasarela.
  3. Incorpora además una tabla paginada de anomalías y un botón de descarga de evidencias en CSV para auditoría interna.
* **Evidencia Visual (Exportación CLI + Los 4 Módulos Gráficos del Dashboard RCA):**
  ![Evidencia Paso 10A — Exportación HTML de Marimo](assets/walkthrough/step-10a-marimo-html-export-cli.png)
  ![Evidencia Paso 10B — Los 4 Módulos Analíticos en rca_dashboard.html](assets/walkthrough/step-10b-rca-charts-showcase.png)

---

### Paso 11: Validación de Reglas de Negocio con Especificaciones Ejecutables BDD (Gherkin)

* **Objetivo Técnico:** Verificar que cada una de las 6 reglas de clasificación de anomalías financieras cumple exactamente con el lenguaje ubicuo acordado entre Ingeniería, Finanzas y Auditoría mediante **Behavior-Driven Development (`pytest-bdd`)**.
* **Comandos:**

  ```bash
  # 1. Inspeccionar la especificación Gherkin en español
  head -n 28 projects/proj-01-reconciliation/tests/features/anomaly_detection_rules.feature

  # 2. Ejecutar exclusivamente la capa de pruebas BDD
  uv run pytest -m bdd -v
  ```

* **Bajo el capó:**
  1. El archivo `tests/features/anomaly_detection_rules.feature` documenta en sintaxis Gherkin (`Característica`, `Escenario`, `Dado`, `Cuando`, `Entonces`) los 6 casos canónicos: `EXACT_MATCH`, `FX_SLIPPAGE`, `FEE_DRIFT`, `SETTLEMENT_LAG`, `ORPHAN_LEDGER` y `ORPHAN_PROVIDER`.
  2. `tests/test_bdd_anomalies.py` inyecta cada escenario aislado en un entorno temporal de DuckDB ejecutando la consulta real `sql/reconcile_movements.sql`, garantizando que la documentación de negocio nunca se desfase del código productivo.
* **Evidencia Visual (Archivo `.feature` + Ejecución de los 6 Escenarios BDD):**
  ![Evidencia Paso 11A — Especificación Gherkin](assets/walkthrough/step-11a-gherkin-feature-spec.png)
  ![Evidencia Paso 11B — Ejecución pytest -m bdd](assets/walkthrough/step-11b-bdd-pytest-run.png)

---

### Paso 12: Ejecución Integral de la Pirámide de Pruebas Automatizadas (18 Tests + Rich)

* **Objetivo Técnico:** Validar la pirámide completa de pruebas automatizadas del repositorio (Unit + Integration + BDD) y revisar el panel ejecutivo renderizado por el plugin personalizado de `Rich` en `conftest.py`.
* **Comando:**

  ```bash
  uv run pytest -v
  ```

* **Bajo el capó:** Pytest descubre y ejecuta los **18 casos de prueba** estructurados en 3 niveles:
  * **Capa Unitaria (`unit` — 8 tests):** `test_reconciliation_generator.py` (3 tests de determinismo, unidades menores enteras y distribución de anomalías), `test_finops_guardrails.py` (3 tests unitarios de carga de umbrales y detección de brechas SLA), `test_shared_smoke.py` (1 smoke test) y `test_reconciliation_smoke.py` (1 smoke test).
  * **Capa de Integración (`integration` — 4 tests):** `test_sql_reconciliation.py` (2 tests validando esquema y 100% de coincidencia SQL vs Ground Truth), `test_excel_audit.py` (1 test integral validando fórmulas vivas y formato condicional contable) y `test_finops_guardrails.py` (1 test de integración validando exportación del payload de alertas).
  * **Capa de Aceptación BDD (`bdd` — 6 tests):** `test_bdd_anomalies.py` validando las 6 variaciones del `Scenario Outline` en Gherkin.
  * Al finalizar la sesión, el hook `pytest_terminal_summary` en `projects/proj-01-reconciliation/tests/conftest.py` imprime una tabla de salud ejecutiva con tiempos de ejecución y estado por nivel de la pirámide.
* **Evidencia Visual:**
  ![Evidencia Paso 12 — Pirámide Completa de 18 Tests con Resumen Rich](assets/walkthrough/step-12-full-test-pyramid-rich.png)

---

### Paso 13: Auditoría de Entregables del Content Engine y Showcase (`deliverables/`)

* **Objetivo Técnico:** Auditar la presencia e integridad de todos los artefactos finales del proyecto: tanto los entregables interactivos de ingeniería/finanzas (`Fintech_Reconciliation_Audit_Model.xlsx` y `rca_dashboard.html`) como los activos de divulgación del *Content Engine Pipeline*.
* **Comando:**

  ```bash
  ls -R projects/proj-01-reconciliation/deliverables/
  ```

* **Bajo el capó:** Verifica la estructura completa del directorio `deliverables/`:
  * `deliverables/article.md`: Artículo técnico pilar de ~9 minutos para blog de ingeniería o CMS.
  * `deliverables/showcase/`:
    * `Fintech_Reconciliation_Audit_Model.xlsx`: Libro interactivo de auditoría financiera en Excel.
    * `portfolio-showcase.md`: Ficha técnica de presentación para el CMS con matriz de KPIs y arquitectura Mermaid.
    * `rca_dashboard.html`: Aplicación web estática autocontenida exportada desde Marimo con los 4 módulos interactivos de causa raíz en Altair.
  * `deliverables/social-drafts/`:
    * `01-linkedin/`: Publicación técnica (`post.md`) y carpeta `visual/` (`image.gif`, `image.jpg`, `prompt.md`).
    * `02-x-carousel/`: Hilo de 6 tweets (`thread-and-slides.md`) y carpeta `visual/` (`image.gif`, `image.jpg`, `prompt.md`).
    * `03-short-video/`: Guion de video vertical de 50s (`script.md`) y carpeta `visual/` (`prompt.md`).
* **Evidencia Visual:**
  ![Evidencia Paso 13 — Árbol Completo de Entregables en deliverables/](assets/walkthrough/step-13-deliverables-tree.png)

---

### Paso 14: Monitoreo Proactivo FinOps, SLA Guardrails y Despacho de Alertas (`finops_guardrails.py`)

* **Objetivo Técnico:** Ejecutar el motor de monitoreo continuo de umbrales financieros (`src/finops_guardrails.py`) sobre el dataset conciliado para evaluar los **4 SLA Gates** (`config/finops_thresholds.json`), renderizar el tablero de incidente en terminal con `Rich` y generar el payload multi-canal para **Slack Block Kit** y **Microsoft Teams Adaptive Cards**.
* **Comandos:**

  ```bash
  # 1. Ejecutar el motor de monitoreo FinOps y despachador de alertas
  uv run python projects/proj-01-reconciliation/src/finops_guardrails.py

  # 2. Inspeccionar el payload JSON exportado para webhooks de Slack y Teams
  head -n 38 projects/proj-01-reconciliation/data/processed/latest_alert_payload.json
  ```

* **Bajo el capó:**
  1. Valida con **Pydantic** (`FinOpsThresholds`) el contrato declarativo en `projects/proj-01-reconciliation/config/finops_thresholds.json`.
  2. Ejecuta consultas vectorizadas en **DuckDB** sobre `reconciled_movements.parquet` para evaluar 4 reglas críticas:
     * `SLA-01-STP-RATE`: Tasa de conciliación automática (umbral `WARNING < 80.0%`, `CRITICAL < 50.0%`).
     * `SLA-02-NET-VARIANCE`: Exposición neta acumulada en dólares (`WARNING > $10,000 USD`, `CRITICAL > $50,000 USD`).
     * `SLA-03-ORPHAN-SURGE`: Conteo total de `ORPHAN_LEDGER` y ráfaga horaria con `DATE_TRUNC('hour', ledger_timestamp)` para detectar caídas de webhooks.
     * `SLA-04-FEE-DRIFT`: Proporción de transacciones que violan el tier contractual del 5.0% de comisión.
  3. Imprime un panel de salud financiera y tabla de impacto con `Rich Console`, y persiste en `data/processed/latest_alert_payload.json` los bloques interactivos para **Slack** y **Microsoft Teams** con botones de acción directa (**"📊 Ver en Excel Audit Model"** y **"🎫 Abrir Ticket DLQ"**).
  4. En CI/CD (`.github/workflows/ci.yml`), actúa como *Quality Gate* devolviendo `exit code 1` ante incidentes de severidad `CRITICAL` (o también `WARNING` si se invoca con `--fail-on-warning`).
  > 📘 Consulta la [Guía de Monitoreo FinOps, Guardrails y Respuesta a Incidentes](005-finops-incident-response-and-guardrails.md) para el runbook completo de escalamiento.
* **Evidencia Visual (Tablero Rich de SLA Gates + Payload JSON Slack/Teams):**
  ![Evidencia Paso 14A — Ejecución de FinOps Guardrails en Terminal](assets/walkthrough/step-14a-finops-guardrails-rich.png)
  ![Evidencia Paso 14B — Payload Multi-Canal Slack Block Kit y Teams Adaptive Card](assets/walkthrough/step-14b-finops-webhook-payload.png)

---

## 🧹 Anexo Operativo: Limpieza y Reinicio del Ciclo (`Clean Slate`)

Aunque todos los scripts generadores del proyecto son **idempotentes y sobrescriben automáticamente** los archivos de ciclos anteriores (`export_reconciliation_datasets(clean_previous=True)`, `run_reconciliation()`, `build_audit_workbook()`, `marimo export html -f` y `run_finops_guardrails()`), puedes ejecutar el siguiente comando en cualquier momento para purgar todos los artefactos derivados antes de iniciar una demostración desde cero:

```bash
rm -f projects/proj-01-reconciliation/data/raw/*.{csv,parquet} \
      projects/proj-01-reconciliation/data/processed/*.{parquet,json} \
      projects/proj-01-reconciliation/deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx \
      projects/proj-01-reconciliation/deliverables/showcase/rca_dashboard.html
```

---

## 🎯 Conclusión del Recorrido

Al completar los **14 pasos**, has validado la cadena de valor completa de un **Data Product de Grado de Ingeniería**:

1. **Generación determinista e idempotente** con tipado estricto en *Minor Currency Units* (`BIGINT`).
2. **Ingesta y transformación analítica OLAP** en memoria con DuckDB (CTEs, `FULL OUTER JOIN` y Window Functions).
3. **Exposición dual para negocio y analítica:** Modelo financiero interactivo en Excel (`Fintech_Reconciliation_Audit_Model.xlsx`) y Dashboard Reactivo de Análisis de Causa Raíz en Marimo + Altair (`rca_dashboard.html`).
4. **Calidad de software verificable:** Pirámide de 18 pruebas automatizadas combinando tests unitarios, pruebas de integración y especificaciones ejecutables BDD en Gherkin con 100% de precisión frente al Ground Truth.
5. **Observabilidad FinOps y Alertas Proactivas:** Guardrails automatizados de umbrales SLA con despacho de payloads para Slack/Teams y compuerta en CI/CD.
6. **Empaquetado de contenido técnico** listo para exhibición en portafolio web y redes profesionales.

---

## 📚 Siguientes Pasos de Lectura

* **Paso 2:** [002 - Guía del Modelo de Auditoría Financiera en Excel](002-excel-audit-guide.md): Diccionario de celdas, convenciones contables GAAP/IFRS, fórmulas dinámicas y matriz de anomalías.
* **Paso 3:** [003 - Preguntas de Negocio e Insights para el CFO](003-cfo-business-questions-and-insights.md): Interpretación estratégica para el CFO, análisis de causa raíz de fugas de capital y playbook con SLAs.
* **Paso 4:** [004 - Guía de Uso del Dashboard RCA Interactivo](004-rca-dashboard-usage-guide.md): Manual detallado de los filtros reactivos, módulos gráficos Altair y exportación de evidencias CSV en Marimo.
* **Paso 5:** [005 - Guía de Monitoreo FinOps, Guardrails y Respuesta a Incidentes](005-finops-incident-response-and-guardrails.md): Matriz de los 4 SLA Gates, payloads de alerta y protocolo de escalamiento operativo.
