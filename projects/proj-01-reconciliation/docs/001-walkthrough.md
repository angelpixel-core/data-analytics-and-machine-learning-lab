# Walkthrough / Golden Path: Proyecto 01 — Conciliación Financiera Multi-Fuente

**Dominio:** Fintech & Cross-border Payments  
**Stack Principal:** DuckDB, SQL (OLAP Window Functions), Python 3.11+, Polars, Parquet, Marimo, Altair, Pytest-BDD, Excel Avanzado  
**Audiencia:** Senior Backend Engineers, Analytics Engineers, Data Analysts & Auditors  

Esta guía documenta el **recorrido dorado (Golden Path)** en **16 pasos secuenciales e idempotentes** para clonar, configurar, limpiar ciclos previos, ejecutar, auditar visualmente y verificar de punta a punta el motor de conciliación bajo **Clean / Hexagonal Architecture (`src/reconciliation/`)**, su capa CLI (`Typer` + `bin/`), el contrato de automatización DX con `Makefile` (`make stack/{stage}`), su modelo contable en Excel, el dashboard interactivo de Análisis de Causa Raíz (RCA), la pirámide de 4 niveles de pruebas automatizadas (63 tests), el sistema de monitoreo FinOps, el **Web Control Plane con FastAPI & Pydantic v2**, y la **contenerización declarativa con Docker Compose (`compose.yml`), PostgreSQL y Floci Azure Emulator**. Cada paso incluye su especificación técnica bajo el capó, las capturas reales del resultado y una **lectura traducida a lenguaje humano y de negocio** debajo de cada imagen.

> ⚡ **Atajo Developer Experience (`Makefile` Agnóstico):**  
> Puedes ejecutar **todos los pasos automatizables de una sola vez** corriendo `make stack/all` en la raíz del repositorio, o invocar cada etapa mediante su comando canónico agnóstico (`make stack/setup`, `make stack/clean`, `make stack/ingest`, `make stack/transform`, `make stack/export`, `make stack/serve`, `make stack/monitor`, `make stack/check`), consultando la ayuda detallada de cada etapa con `make stack/<stage>/help`. Consulta la [Guía de Arquitectura de Sistemas, Bounded Contexts y Blueprint de Solución](006-architecture-and-solution-design.md) para el detalle completo.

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
9. [Paso 9: Exploración Interactiva de Causa Raíz (RCA) en Marimo y DuckDB (`http://localhost:2718`)](#paso-9-exploración-interactiva-de-causa-raíz-rca-en-marimo-y-duckdb-httplocalhost2718)
10. [Paso 10: Exportación Reproducible y Showcase del Dashboard Estático (`rca_dashboard.html`)](#paso-10-exportación-reproducible-y-showcase-del-dashboard-estático-rca_dashboardhtml)
11. [Paso 11: Validación de Reglas de Negocio con Especificaciones Ejecutables BDD (Gherkin)](#paso-11-validación-de-reglas-de-negocio-con-especificaciones-ejecutables-bdd-gherkin)
12. [Paso 12: Ejecución Integral de la Pirámide de Pruebas Automatizadas (63 Tests en 4 Niveles + Rich)](#paso-12-ejecución-integral-de-la-pirámide-de-pruebas-automatizadas-63-tests-en-4-niveles--rich)
13. [Paso 13: Auditoría de Entregables del Content Engine y Showcase (`docs/showcase/` y `docs/publications/`)](#paso-13-auditoría-de-entregables-del-content-engine-y-showcase-docsshowcase-y-docspublications)
14. [Paso 14: Monitoreo Proactivo FinOps, SLA Guardrails y Despacho de Alertas (`bin/monitor`)](#paso-14-monitoreo-proactivo-finops-sla-guardrails-y-despacho-de-alertas-binmonitor)
15. [Paso 15: Web Control Plane en FastAPI, Validación Pydantic v2 e Ingesta de Webhooks (`make stack/serve/api`)](#paso-15-web-control-plane-en-fastapi-validación-pydantic-v2-e-ingesta-de-webhooks-make-stackserveapi)
16. [Paso 16: Despliegue Contenerizado Declarativo con Docker Compose, PostgreSQL y Floci (`make stack/docker/up`)](#paso-16-despliegue-contenerizado-declarativo-con-docker-compose-postgresql-y-floci-make-stackdockerup)

---

### Paso 1: Clonación del Repositorio y Configuración de Entorno con `uv`

* **Objetivo Técnico:** Clonar el monorepo, crear un entorno virtual hermético sincronizado con el lockfile oficial y activar los Git Hooks versionados.
* **Comandos:**

  ```bash
  # 1. Clonar el repositorio
  git clone <url-del-repositorio>
  cd data-analytics-and-machine-learning-lab

  # 2. Sincronizar dependencias (sync) y activar .githooks con el target canónico agnóstico:
  make stack/setup
  # (Equivalente manual: uv sync --all-groups && git config core.hooksPath .githooks)
  ```

* **Bajo el capó:** `uv` lee el archivo `uv.lock` y `pyproject.toml`, crea el directorio `.venv/` aislado e instala las versiones exactas de las librerías analíticas (`duckdb`, `polars`, `openpyxl`, `marimo`, `altair`, `pytest`, `pytest-bdd`, `rich` y `ruff`) sin requerir compiladores locales ni interferir con la versión global de Python. A su vez, `git config core.hooksPath .githooks` enlaza los hooks del repositorio (`.githooks/pre-commit` y `.githooks/pre-push`) para auto-corregir con Ruff cualquier archivo antes de cada commit y ejecutar el linter, formatter y `pytest` antes de cada push.
* **Evidencia Visual:**
  ![Evidencia Paso 1 — Sincronización con uv](assets/walkthrough/step-01-uv-sync.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** En la terminal vemos cómo en apenas 13 milisegundos quedan instalados y auditados los **111 paquetes** del proyecto. En términos prácticos para el equipo: cualquier analista o auditor que descargue este repositorio en otra computadora tendrá exactamente las mismas versiones de software y obtendrá los mismos números al centavo, eliminando por completo el clásico problema de *"en mi máquina sí funcionaba"*.

---

### Paso 2: Verificación de Integridad y Estándares con Linter y Smoke Tests

* **Objetivo Técnico:** Comprobar que el espacio de trabajo cumple con los estándares estrictos de estilo de código (PEP 8, longitud $\le 100$ caracteres, formato canónico) y ejecutar los tests preliminares de arquitectura.
* **Comandos:**

  ```bash
  # 1. Validar linter y formateador (o auto-reparar con --fix / ruff format .)
  uv run ruff check .
  uv run ruff format --check .

  # 2. Ejecutar smoke test de integridad del dominio
  uv run pytest projects/proj-01-reconciliation/tests/unit/reconciliation_engine/test_reconciliation_domain.py -v
  ```

* **Bajo el capó:** Ruff analiza el AST completo de los módulos de Python en milisegundos comprobando imports no utilizados, convenciones de tipado estricto y formato canónico (idéntico al job `lint` en `.github/workflows/ci.yml`). Además, los hooks `.githooks/pre-commit` y `.githooks/pre-push` ejecutan automáticamente `uv run ruff check --fix` y `uv run ruff format` si detectan desvíos. Pytest comprueba que la estructura base del dominio y los slices verticales están inicializados correctamente.
* **Evidencia Visual (Linter + Smoke Test):**
  ![Evidencia Paso 2A — Ruff Check & Format](assets/walkthrough/step-02a-ruff-check.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** La confirmación `All checks passed!` y `48 files already formatted` nos garantiza que no hay errores de sintaxis, variables sueltas ni código desordenado en todo el repositorio antes de empezar a procesar dinero.

  ![Evidencia Paso 2B — Smoke Test](assets/walkthrough/step-02b-smoke-test.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Esta es nuestra "prueba de humo" (*Smoke Test*): verifica en menos de medio segundo que los cimientos del proyecto están bien conectados y que el tablero resumen de pruebas (el cuadro inferior de `Rich`) reporta un **100% OK** antes de cargar volúmenes reales de transacciones.

---

### Paso 3: Limpieza de Ciclos Previos y Generación Determinista de Datasets Sintéticos (Minor Currency Units)

* **Objetivo Técnico:** Limpiar cualquier artefacto residual de corridas previas y producir 1,500 transacciones deterministas del libro contable interno (*Core Ledger*) y sus extractos correspondientes de *PayPal* y *Wise*, inyectando 6 anomalías de conciliación controladas.
* **Comandos:**

  ```bash
  # 1. Limpieza idempotente de artefactos previos mediante Makefile agnóstico
  make stack/clean

  # 2. Generar (generate) datasets sintéticos con el target canónico agnóstico:
  make stack/ingest SEED=42 TXS=1500
  # (O vía entrypoint CLI en bin/: uv run python projects/proj-01-reconciliation/bin/ingest)

  # 3. Verificar los 8 archivos generados en data/raw/
  ls -lh projects/proj-01-reconciliation/data/raw/
  ```

* **Bajo el capó:**
  1. **Idempotencia y Limpieza Automática (`clean_previous=True`):** Antes de escribir nuevos datos, `export_reconciliation_datasets()` purga automáticamente cualquier archivo `.csv` o `.parquet` preexistente en `data/raw/` para evitar colisiones o datos huérfanos de ciclos anteriores.
  2. Fija la semilla aleatoria `seed=42` para garantizar 100% de reproducibilidad en cualquier máquina.
  3. Modela importes financieros exclusivamente como enteros en céntimos (`amount_cents: BIGINT`), erradicando los desvíos numéricos por redondeo de coma flotante IEEE 754.
  4. Proyecta cada transacción hacia extractos externos aplicando lógica de comisiones y desfases (`EXACT_MATCH`, `SETTLEMENT_LAG`, `FEE_DRIFT`, `FX_SLIPPAGE`, `ORPHAN_LEDGER` y `ORPHAN_PROVIDER`).
  5. Exporta los datos crudos a `projects/proj-01-reconciliation/data/raw/` en formato dual (CSV y Parquet) junto con `reconciliation_ground_truth.parquet`.
* **Evidencia Visual (Ejecución del Generador + Archivos en Disco):**
  ![Evidencia Paso 3A — Ejecución del Generador](assets/walkthrough/step-03a-generator-run.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Aquí vemos cómo el simulador financiero fabrica los cuatro libros de datos que necesita toda conciliación real: nuestro libro contable interno (`core_ledger`), el extracto bancario de `PayPal`, el extracto de `Wise` y una "hoja de respuestas oficial" (`reconciliation_ground_truth`) que nos servirá más adelante para comprobar que nuestro motor no se equivoque en ni una sola operación.

  ![Evidencia Paso 3B — Archivos en data/raw/](assets/walkthrough/step-03b-raw-files-tree.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** En el listado de archivos vemos por qué guardamos cada tabla en dos formatos: **`.csv`** para que cualquier contador pueda abrirlo con doble clic en un visor de texto o planilla, y **`.parquet`** (que pesa menos de la mitad, p. ej. `20K` vs `44K` en `paypal_statement`) para que el motor analítico DuckDB lo procese a máxima velocidad y conservando los tipos de datos exactos en centavos enteros.

---

### Paso 4: Validación Unitaria del Generador y Consistencia de Ground Truth

* **Objetivo Técnico:** Verificar estadísticamente que las distribuciones de anomalías, la ausencia de nulos críticos y los contratos de datos Polars cumplen los requerimientos.
* **Comando:**

  ```bash
  uv run pytest projects/proj-01-reconciliation/tests/unit/reconciliation_engine/test_synthetic_generator.py -v
  ```

* **Bajo el capó:** Pytest ejecuta 3 pruebas unitarias aisladas (`@pytest.mark.unit`):
  * `test_generator_determinism`: Valida que dos ejecuciones sucesivas con la misma semilla produzcan dataframes idénticos bit a bit.
  * `test_minor_currency_units_are_integers`: Inspecciona que todos los importes monetarios sean números enteros estrictos (`Int64`), sin decimales flotantes.
  * `test_ground_truth_contains_expected_anomalies`: Verifica que las categorías de anomalía se encuentren presentes en las proporciones esperadas.
* **Evidencia Visual:**
  ![Evidencia Paso 4 — Tests Unitarios del Generador](assets/walkthrough/step-04-generator-unit-tests.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Antes de cruzar los pagos, auditamos la materia prima. Los **3 `PASSED` en verde** certifican tres reglas de oro financieras: (1) que los datos son 100% repetibles, (2) que ningún monto usa decimales aproximados que puedan inventar o perder centavos por redondeo, y (3) que están presentes todos los casos de fallo que ocurren en la vida real (retrasos, recargos de comisión, diferencias de cambio y pagos huérfanos).

---

### Paso 5: Ejecución del Motor Analítico DuckDB (CTEs & Window Functions)

* **Objetivo Técnico:** Ejecutar el caso de uso `RunReconciliationCommand` procesando los archivos Parquet en memoria con `DuckDBAdapter` y contrastar los resultados clasificados contra la verdad fundamental (*Ground Truth*).
* **Comando:**

  ```bash
  # Conciliar (reconcile) movimientos con el target canónico agnóstico:
  make stack/transform

  # O invocando directamente el entrypoint CLI de bin/:
  uv run python projects/proj-01-reconciliation/bin/transform
  ```

* **Bajo el capó:**
  1. DuckDB inicializa un contexto OLAP en memoria (`:memory:`) sin necesidad de levantar un servidor externo.
  2. Ejecuta la consulta declarativa `projects/proj-01-reconciliation/src/reconciliation/infrastructure/persistence/sql/reconcile_movements.sql`:
     * **CTEs de Normalización:** Estandariza esquemas dispares de PayPal y Wise bajo una interfaz unificada.
     * **`FULL OUTER JOIN`:** Realiza un pareo bidireccional sobre `transaction_reference`, aislando transacciones huérfanas en ambos extremos.
     * **Clasificador Multicondicional:** Aplica las reglas de negocio para catalogar cada movimiento en una de las 6 categorías.
     * **Window Functions:** Calcula en una sola pasada la varianza acumulada histórica por divisa (`running_variance_by_currency_cents`), el conteo acumulado de incidencias por pasarela y el ranking de severidad (`DENSE_RANK`).
  3. Limpia cualquier `.parquet` previo en `data/processed/` y escribe `reconciled_movements.parquet`.
  4. Compara fila por fila `audit_status` vs `reconciliation_ground_truth.parquet`, logrando **1500/1500 (100.00% coincidencia)**.
* **Evidencia Visual:**
  ![Evidencia Paso 5 — Ejecución DuckDB vs Ground Truth](assets/walkthrough/step-05-duckdb-reconciliation-run.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Este es el corazón del proyecto. La línea **`Validación contra Ground Truth: 1500/1500 (100.00% coincidencia)`** significa que nuestro motor SQL cruzó las 1,500 operaciones entre nuestro libro interno, PayPal y Wise, y diagnosticó con **precisión perfecta del 100%** cuáles pagos cuadraron y exactamente por qué falló cada uno de los demás.

---

### Paso 6: Auditoría Interactiva y Exploración Analítica en CLI / DuckDB

* **Objetivo Técnico:** Ejecutar los casos de uso de consulta (`GetReconciliationSummaryQuery` y `GetTopVariancesByCurrencyQuery`) sobre el archivo Parquet procesado para analizar la distribución agregada de varianzas monetarias y el ranking de severidad calculado con Window Functions (`DENSE_RANK` y `SUM() OVER`).
* **Comandos:**

  ```bash
  # 1. Distribución agregada por estado de auditoría (sub-target canónico agnóstico)
  make stack/transform/summary
  # (O vía CLI: uv run python projects/proj-01-reconciliation/bin/reconcile-cli summary)

  # 2. Inspección de Window Functions: Top 2 mayores desvíos por divisa (DENSE_RANK)
  make stack/transform/ranking TOP_N=2 LIMIT=8
  # (O vía CLI: uv run python projects/proj-01-reconciliation/bin/reconcile-cli ranking --top-n 2 --limit 8)
  ```
* **Bajo el capó:** DuckDB aprovecha su motor de ejecución vectorizado y *projection pushdown* para leer únicamente las columnas requeridas del archivo Parquet en disco, agregando métricas en milisegundos y renderizando tablas ASCII formateadas en consola.
* **Evidencia Visual (Desglose por Estado + Ranking con Window Functions):**
  ![Evidencia Paso 6A — Desglose por Estado en DuckDB](assets/walkthrough/step-06a-duckdb-status-breakdown.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Esta tabla resume la foto completa del mes en 6 renglones: **1,057 operaciones (`EXACT_MATCH`)** conciliaron con `$0.0` de diferencia; **142 (`SETTLEMENT_LAG`)** y **119 (`FEE_DRIFT`)** tampoco tienen descuadre en el monto bruto (`$0.0`), pero requieren seguimiento por demora o exceso de comisión; mientras que el descuadre de caja real está concentrado en los **41 pagos huérfanos internos (`ORPHAN_LEDGER`, `$9,424.98 USD`)**, los **30 huérfanos de pasarela (`ORPHAN_PROVIDER`, `-$6,193.75 USD`)** y las **111 diferencias de cambio (`FX_SLIPPAGE`, `$360.21 USD` netos)**.

  ![Evidencia Paso 6B — Ranking Window Functions en DuckDB](assets/walkthrough/step-06b-duckdb-window-ranking.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Si el Gerente de Finanzas pregunta *"¿cuáles son los 2 casos más graves que debo resolver hoy en cada moneda (ARS, EUR, GBP, USD)?"*, esta segunda tabla se los entrega ordenados en bandeja (`variance_rank_in_currency = 1 y 2`). Vemos, por ejemplo, que el caso #1 en dólares es la transacción `TX-101053` (`ORPHAN_PROVIDER` en Wise por `-$3,495.55 USD`), permitiendo atacar primero donde hay más dinero en juego.

---

### Paso 7: Generación Automatizada del Modelo de Auditoría en Excel

* **Objetivo Técnico:** Ejecutar el caso de uso `ExportExcelAuditCommand` (`OpenPyXLAuditExporterAdapter`) para construir programáticamente el libro `.xlsx` interactivo con fórmulas vivas, tarjetas KPI y formato condicional semafórico.
* **Comando:**

  ```bash
  # Exportar el libro interactivo Excel (excel) con el sub-target canónico agnóstico:
  make stack/export/excel SAMPLE_SIZE=100

  # O invocando directamente el entrypoint CLI de bin/:
  uv run python projects/proj-01-reconciliation/bin/export --format excel --sample-size 100
  ```

* **Bajo el capó:**
  1. Carga una muestra representativa de 100 transacciones con Polars.
  2. Utiliza `openpyxl` para construir y sobrescribir dos pestañas en `docs/showcase/Fintech_Reconciliation_Audit_Model.xlsx`:
     * `Executive Summary`: 5 tarjetas KPI superiores con fórmulas dinámicas (`COUNTA`, `COUNTIF`, `SUM`) y la tabla de resumen `Audit Status Breakdown` con `SUMIF`.
     * `Ledger Reconciliation`: Matriz detallada con fórmulas vivas de cruce (`H + I` para neto de proveedor, `E - H` para varianza) y fórmula anidada `IF` para cálculo reactivo del estado de auditoría.
  3. Aplica estilos tipográficos institucionales (Navy `#1F4E79`, formato contable `$#,##0.00;($#,##0.00);"-"`) y reglas de formato condicional semafórico.
* **Evidencia Visual:**
  ![Evidencia Paso 7 — Generación del Modelo Excel](assets/walkthrough/step-07-excel-generator-run.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Aquí confirmamos que el sistema generó de forma 100% automática el archivo `Fintech_Reconciliation_Audit_Model.xlsx` (`15K`). En vez de que un analista pase horas copiando, pegando y armando fórmulas en Excel con riesgo de error humano, Python construye el libro contable completo con sus fórmulas y colores en menos de un segundo.

---

### Paso 8: Inspección y Validación Visual del Modelo en Excel

* **Objetivo Técnico:** Abrir y verificar visualmente en la aplicación de hoja de cálculo la reactividad de las fórmulas, la integridad de las tarjetas KPI y el semáforo de auditoría en ambas pestañas.
* **Comando:**

  ```bash
  open projects/proj-01-reconciliation/docs/showcase/Fintech_Reconciliation_Audit_Model.xlsx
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
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Esta es la **Pestaña 1 (`Executive Summary`)** diseñada para el Director Financiero (CFO). Arriba muestra las 5 tarjetas resumen: sobre una muestra de **100 transacciones**, **61 cuadraron perfecto** y **39 presentan incidencias**, con un flujo neto de caja de **`($4,812.11)`** (entre paréntesis y en rosa suave porque en contabilidad indica salida neta de fondos) y un descuadre neto de conciliación de **`$2,163.26`**. Debajo, la tabla desglosa exactamente cuántas operaciones y cuántos dólares corresponden a cada tipo de anomalía usando fórmulas vivas que se recalculan solas.

  ![Evidencia Paso 8B — Pestaña Ledger Reconciliation en Excel](assets/walkthrough/step-08b-excel-ledger-reconciliation.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Esta es la **Pestaña 2 (`Ledger Reconciliation`)**, la mesa de trabajo diaria del analista contable. Cada fila es una transacción comparando lo que dice nuestro libro interno (`Columna E`) contra lo que liquidó PayPal o Wise (`Columnas H, I, J`). La `Columna L (Audit Status)` funciona como un semáforo visual automático (verde para `EXACT_MATCH`, amarillo/ámbar para `FEE_DRIFT` y `FX_SLIPPAGE`, naranja/rojo para `ORPHAN_LEDGER`) y la `Columna M (Action Required)` le indica al analista qué acción tomar en cada renglón (*"None - Settled"*, *"Check FX conversion rate"*, *"Review gateway fee tier"* o *"Investigate missing webhook"*).

---

### Paso 9: Exploración Interactiva de Causa Raíz (RCA) en Marimo y DuckDB (`http://localhost:2718`)

* **Objetivo Técnico:** Levantar la aplicación analítica interactiva de **Análisis de Causa Raíz (RCA)** en `http://localhost:2718/` construida con **Marimo**, **DuckDB** y **Altair** para trabajar bloque a bloque o filtrar dinámicamente por proveedor, divisa, estado de auditoría y umbral de varianza ("What-If").
* **Comandos:**

  ```bash
  # Servir la aplicación interactiva de Root Cause Analysis (rca) con el target canónico agnóstico:
  make stack/serve PORT=2718

  # O invocando directamente el entrypoint CLI de bin/ o Marimo:
  uv run python projects/proj-01-reconciliation/bin/serve --port 2718
  uv run marimo edit projects/proj-01-reconciliation/src/reconciliation/interfaces/web/marimo/reconciliation_rca.py
  ```

* **Bajo el capó:**
  1. Marimo construye un grafo acíclico dirigido (DAG) de **8 bloques funcionales (20 celdas reactivas)** en Python puro (`src/reconciliation/interfaces/web/marimo/reconciliation_rca.py`).
  2. Al cambiar cualquiera de los 4 controles interactivos (`provider_filter`, `status_filter`, `currency_filter`, `min_variance_slider`), DuckDB re-ejecuta en milisegundos las consultas SQL parametrizadas sobre `reconciled_movements.parquet`.
  3. Recalcula en tiempo real las **6 tarjetas KPI ejecutivas** y todos los gráficos de causa raíz.
  > 📘 **¿Quieres ver la captura y explicación de cada uno de los 8 bloques que se abren en `http://localhost:2718/`?** Consulta la [**Guía Completa y Anatomía Bloque a Bloque del Dashboard RCA (`004-rca-dashboard-usage-guide.md`)**](004-rca-dashboard-usage-guide.md).
* **Evidencia Visual (Servidor Marimo + Controles y Tarjetas KPI Reactivas):**
  ![Evidencia Paso 9A — Servidor Reactivo Marimo](assets/walkthrough/step-09a-marimo-server-cli.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** En la consola vemos el encendido del servidor local de **Marimo** en `http://localhost:2718`, confirmando que las 20 celdas del notebook y las 1,518 filas del dataset se cargaron en apenas 12 milisegundos listos para responder en el navegador.

  ![Evidencia Paso 9B — Controles Interactivos y 6 KPI Cards del Dashboard RCA](assets/walkthrough/step-09b-rca-kpi-and-filters.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Esta es la parte superior de la aplicación web. Arriba el analista tiene los **4 filtros interactivos** (`Proveedor de Pago`, `Estado de Auditoría`, `Divisa Operativa` y el deslizador de `Varianza Mínima Absoluta (USD)` para hacer simulaciones *"What-If"*), e inmediatamente debajo las **6 tarjetas de impacto financiero**: sobre **`1,500`** registros seleccionados, una **Tasa STP Reactiva del `70.5%` (`1,057` cuadradas)**, **`443` anomalías/discrepancias**, una **Varianza Neta Filtrada de `$3,591.44 USD`**, una **Exposición Máxima Individual de `$3,473.55 USD`** y **`SETTLEMENT_LAG`** como anomalía dominante.

---

### Paso 10: Exportación Reproducible y Showcase del Dashboard Estático (`rca_dashboard.html`)

* **Objetivo Técnico:** Exportar el notebook de Marimo como un artefacto web estático autocontenido (`docs/showcase/rca_dashboard.html`) para el portafolio y auditar sus 4 módulos gráficos de causa raíz junto con la tabla de anomalías y exportador CSV.
* **Comandos:**

  ```bash
  # 1. Exportar el notebook a HTML estático mediante sub-target agnóstico:
  make stack/export/html
  # (O vía entrypoint CLI de bin/: uv run python projects/proj-01-reconciliation/bin/export --format html)

  # 2. Abrir el reporte exportado directamente en el navegador (no requiere live server)
  open projects/proj-01-reconciliation/docs/showcase/rca_dashboard.html
  ```

* **Bajo el capó:**
  1. El comando `marimo export html ... --no-include-code -f` ejecuta de principio a fin las 20 celdas del notebook validando que no existan excepciones, oculta el código Python para presentar una interfaz ejecutiva limpia, empaqueta las especificaciones Vega-Lite de **Altair** y sobrescribe `docs/showcase/rca_dashboard.html` (~3 MB).
  2. **¿Por qué no requiere *live server* para abrirse?** A diferencia de `make stack/serve` (`http://localhost:2718`, donde un kernel Python + DuckDB vivo recalcula el SQL al cambiar los dropdowns), `rca_dashboard.html` empaqueta la instantánea completa de los resultados (`1,500` registros) y los gráficos interactivos Vega-Lite en el propio archivo HTML para que pueda abrirse con doble clic (`file://`) o alojarse en cualquier CDN estático.
  3. El reporte incluye los **4 Módulos Analíticos de Causa Raíz** y el **Exportador de Evidencias CSV**:
     * **Módulo 1 (`FX_SLIPPAGE`):** Dispersión de tasas implícitas y fuga cambiaria agregada (`$1,700.87 USD` sobre `98` transacciones).
     * **Módulo 2 (`FEE_DRIFT`):** Histograma de comisión porcentual efectiva frente a la línea roja del umbral contractual del **5.0%** (`120` transacciones sobre `1,459` calculables).
     * **Módulo 3 (`SETTLEMENT_LAG`):** Distribución horaria de retrasos de liquidación frente al **SLA de 72h** con detección de fin de semana (`mediana 0.5h` y `470` transacciones en fin de semana / feriado).
     * **Módulo 4 (`ORPHAN_LEDGER` / `ORPHAN_PROVIDER`):** Serie temporal diaria y anillo por proveedor (`80` transacciones huérfanas con exposición neta de `$1,890.57 USD`).
* **Evidencia Visual (Exportación CLI + Los 4 Módulos Gráficos y Tabla de Anomalías en `rca_dashboard.html`):**
  ![Evidencia Paso 10A — Exportación HTML de Marimo](assets/walkthrough/step-10a-marimo-html-export-cli.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Aquí vemos cómo todo el dashboard interactivo se empaqueta en un único archivo portátil `rca_dashboard.html` de `2.9 MB`. Esto permite enviarle el reporte por correo o subirlo al portafolio web para que un director o reclutador pueda explorar los gráficos en su navegador sin tener que instalar Python ni bases de datos.

  ![Evidencia Paso 10B — Los 4 Módulos Analíticos Reales en rca_dashboard.html](assets/walkthrough/step-10b-rca-charts-showcase.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** En este mosaico real capturado desde `rca_dashboard.html` vemos los **4 diagnósticos de causa raíz** juntos (cuyos recortes individuales en alta resolución se encuentran en `assets/walkthrough/rca-html-02..05`):
  > * **Arriba a la izquierda (Módulo 1 — FX Slippage):** Muestra la dispersión de tasa cambiaria implícita vs. varianza en dólares, cuantificando **`$1,700.87 USD` de fuga agregada sobre `98` transacciones** con deslizamiento cambiario entre PayPal y Wise.
  > * **Arriba a la derecha (Módulo 2 — Fee Drift):** La línea roja punteada marca el tope de comisión del **5.0%** firmado por contrato; a la derecha de esa línea identificamos **`120` transacciones** (entre 6.5% y 8.0% de comisión) sobre **`1,459` registros con fee calculable**.
  > * **Abajo a la izquierda (Módulo 3 — Settlement Lag):** Muestra una **mediana de retraso de `0.5h`** frente a la línea roja de **`SLA 72h`**, distinguiendo en color naranja las **`470` transacciones que caen en fin de semana / feriado** (cuello de botella bancario).
  > * **Abajo a la derecha (Módulo 4 — Orphan Diagnostics):** Serie temporal diaria y anillo de distribución por proveedor que contabiliza **`80` transacciones huérfanas detectadas** con una **exposición neta de `$1,890.57 USD`**.

  ![Evidencia Paso 10C — Tabla de Anomalías Filtradas y Exportador CSV en rca_dashboard.html](assets/walkthrough/rca-html-06-table-and-csv-export.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Al final de `rca_dashboard.html` se presenta la **Tabla de Anomalías Filtradas (`443` registros, mostrando los `200` de mayor impacto encabezados por `TX-101285` con `$3,473.55 USD`)** y el botón **`⬇️ Descargar 443 anomalías filtradas (.csv)`** para entregar la evidencia lista al equipo de Compliance y Tesorería.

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
  1. El archivo `tests/features/anomaly_detection_rules.feature` documenta en sintaxis Gherkin (`Feature`, `Scenario Outline`, `Given`, `When`, `Then`) los 6 casos canónicos: `EXACT_MATCH` (crédito y débito), `FX_SLIPPAGE`, `FEE_DRIFT`, `SETTLEMENT_LAG` y `ORPHAN_LEDGER`.
  2. `tests/test_bdd_anomalies.py` inyecta cada escenario aislado en un entorno temporal de DuckDB ejecutando la consulta real `src/reconciliation/infrastructure/persistence/sql/reconcile_movements.sql`, garantizando que la documentación de negocio nunca se desfase del código productivo.
* **Evidencia Visual (Archivo `.feature` + Ejecución de los 6 Escenarios BDD):**
  ![Evidencia Paso 11A — Especificación Gherkin](assets/walkthrough/step-11a-gherkin-feature-spec.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Estamos viendo reglas contables escritas en lenguaje humano estructurado (`Feature / Scenario Outline / Given / When / Then`). Cualquier auditor o gerente de negocio puede leer este archivo sin saber programar y entender qué condiciones exactas disparan cada alerta; y lo mejor es que ese mismo texto se ejecuta como una prueba automática sobre el motor SQL.

  ![Evidencia Paso 11B — Ejecución pytest -m bdd](assets/walkthrough/step-11b-bdd-pytest-run.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Aquí vemos cómo los **6 escenarios de negocio** (`TX-MATCH-01`, `TX-MATCH-02`, `TX-SLIP-01`, `TX-FEE-01`, `TX-LAG-01` y `TX-ORPH-01`) pasan en verde (`6 passed`), confirmando en el cuadro inferior (`Living Documentation`) que tanto el diagnóstico de estado como la acción recomendada coinciden al 100% con el manual de auditoría.

---

### Paso 12: Ejecución Integral de la Pirámide de Pruebas Automatizadas (63 Tests en 4 Niveles + Rich)

* **Objetivo Técnico:** Validar la pirámide completa de pruebas automatizadas del repositorio (Unit + Integration + BDD + E2E) y revisar el panel ejecutivo renderizado por el plugin personalizado de `Rich` en `conftest.py`.
* **Comando:**

  ```bash
  # Ejecutar la suite completa de 63 tests:
  make stack/test
  # (O vía subniveles: make stack/test/unit, make stack/test/integration, make stack/test/acceptance, make stack/test/e2e)
  ```

* **Bajo el capó:** Pytest descubre y ejecuta los **63 casos de prueba** estructurados en 4 niveles según el patrón *Vertical Slice Testing*:
  * **Capa Unitaria (`unit` — 19 tests):** Invariantes monetarias `Money`, modelos de dominio puro, generadores sintéticos, reglas FinOps y validadores de DTOs en Rust con Pydantic v2 (`test_pydantic_dtos.py`).
  * **Capa de Integración (`integration` — 21 tests):** Consultas analíticas DuckDB, persistencia Parquet, adaptador transaccional `PostgresAuditAdapter` con fallback y firma SHA-256 (`test_postgres_audit.py`), modelo OpenPyXL, consultas forenses RCA y endpoints HTTP de FastAPI (`test_fastapi_endpoints.py`).
  * **Capa de Aceptación BDD (`bdd` — 18 tests):** 4 Features Gherkin exhaustivos desacoplados en step definitions modulares (`01_ingestion`, `02_anomalies`, `03_guardrails`, `04_excel`).
  * **Capa End-to-End (`e2e` — 5 tests):** Ejecución real de binarios en `bin/` (`reconcile-cli`, `ingest`, `transform`, `export`, `monitor`) mediante subprocesos de caja negra.
  * Al finalizar la sesión, el hook `pytest_terminal_summary` en `projects/proj-01-reconciliation/tests/conftest.py` imprime la tabla de salud ejecutiva con tiempos de ejecución y estado por nivel de la pirámide.
* **Evidencia Visual:**
  ![Evidencia Paso 12 — Pirámide Completa de Tests con Resumen Rich](assets/walkthrough/step-12-full-test-pyramid-rich.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Este es el certificado de calidad integral del software: las **63 pruebas automatizadas** divididas en sus 4 capas (19 Unitarias, 21 de Integración, 18 de Reglas de Negocio BDD y 5 de E2E de subproceso) pasan con **0 fallos**, otorgando la calificación final **`EXCELLENT`** en el tablero de salud corporativo.

---

### Paso 13: Auditoría de Entregables del Content Engine y Showcase (`docs/showcase/` y `docs/publications/`)

* **Objetivo Técnico:** Auditar la presencia e integridad de todos los artefactos finales del proyecto: tanto los entregables interactivos de ingeniería/finanzas (`Fintech_Reconciliation_Audit_Model.xlsx` y `rca_dashboard.html` en `docs/showcase/`) como los activos de divulgación del *Content Engine Pipeline* en `docs/publications/`.
* **Comando:**

  ```bash
  ls -R projects/proj-01-reconciliation/docs/showcase/ projects/proj-01-reconciliation/docs/publications/
  ```

* **Bajo el capó:** Verifica la estructura completa de los directorios de divulgación y producto:
  * `docs/publications/article.md`: Artículo técnico pilar de ~9 minutos para blog de ingeniería o CMS.
  * `docs/showcase/`:
    * `Fintech_Reconciliation_Audit_Model.xlsx`: Libro interactivo de auditoría financiera en Excel.
    * `portfolio-showcase.md`: Ficha técnica de presentación para el CMS con matriz de KPIs y arquitectura Mermaid.
    * `rca_dashboard.html`: Aplicación web estática autocontenida exportada desde Marimo con los 4 módulos interactivos de causa raíz en Altair.
  * `docs/publications/social-drafts/`:
    * `01-linkedin/`: Publicación técnica (`post.md`) y carpeta `visual/` (`image.gif`, `image.jpg`, `prompt.md`).
    * `02-x-carousel/`: Hilo de 6 tweets (`thread-and-slides.md`) y carpeta `visual/` (`image.gif`, `image.jpg`, `prompt.md`).
    * `03-short-video/`: Guion de video vertical de 50s (`script.md`) y carpeta `visual/` (`prompt.md`).
* **Evidencia Visual:**
  ![Evidencia Paso 13 — Árbol Completo de Entregables en showcase y publications](assets/walkthrough/step-13-deliverables-tree.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Aquí comprobamos que el proyecto no termina solo en código: las carpetas `docs/showcase/` y `docs/publications/` reúnen todos los productos listos para mostrar al mundo o entregar a dirección (el modelo de Excel descargable, la aplicación web interactiva `rca_dashboard.html`, el artículo técnico de arquitectura y las piezas gráficas para LinkedIn y X).

---

### Paso 14: Monitoreo Proactivo FinOps, SLA Guardrails y Despacho de Alertas (`bin/monitor`)

* **Objetivo Técnico:** Ejecutar el caso de uso `EvaluateFinOpsGuardrailsCommand` (`bin/monitor`) sobre el dataset conciliado para evaluar los **4 SLA Gates** (`config/finops_thresholds.json`), renderizar el tablero de incidente en terminal con `RichConsoleAdapter` y generar el payload multi-canal con `MultiChannelWebhookAdapter` para **Slack Block Kit**, **Microsoft Teams Adaptive Cards** y **WhatsApp Cloud API**.
* **Comandos:**

  ```bash
  # 1. Evaluar los SLA guardrails FinOps con el target canónico agnóstico:
  make stack/monitor STRICT=false
  # (O vía entrypoint CLI en bin/: uv run python projects/proj-01-reconciliation/bin/monitor)

  # 2. Inspeccionar el payload JSON exportado para webhooks de Slack, Teams y WhatsApp
  head -n 38 projects/proj-01-reconciliation/data/processed/latest_alert_payload.json
  ```

* **Bajo el capó:**
  1. Valida mediante `FinOpsThresholds.from_json_file()` el contrato declarativo en `projects/proj-01-reconciliation/config/finops_thresholds.json`.
  2. Ejecuta consultas vectorizadas en **DuckDB** (`DuckDBAdapter.evaluate_guardrails()`) sobre `reconciled_movements.parquet` para evaluar 4 reglas críticas:
     * `SLA-01-STP-RATE`: Tasa de conciliación automática (umbral `WARNING < 80.0%`, `CRITICAL < 50.0%`).
     * `SLA-02-NET-VARIANCE`: Exposición neta acumulada en dólares (`WARNING > $10,000 USD`, `CRITICAL > $50,000 USD`).
     * `SLA-03-ORPHAN-SURGE`: Conteo total de `ORPHAN_LEDGER` y ráfaga horaria con `DATE_TRUNC('hour', ledger_timestamp)` para detectar caídas de webhooks.
     * `SLA-04-FEE-DRIFT`: Proporción de transacciones que violan el tier contractual del 5.0% de comisión.
  3. Imprime un panel de salud financiera y tabla de impacto con `RichConsoleAdapter`, y persiste en `data/processed/latest_alert_payload.json` los bloques interactivos de `MultiChannelWebhookAdapter` para **Slack**, **Microsoft Teams** y **WhatsApp Cloud API** con botones de acción directa (**"📊 Ver en Excel Audit Model"** y **"🎫 Abrir Ticket DLQ"**).
  4. En CI/CD (`.github/workflows/ci.yml`), actúa como *Quality Gate* devolviendo `exit code 1` ante incidentes de severidad `CRITICAL` (o `exit code 2` ante `WARNING` si se invoca con `--fail-on-warning`).
  > 📘 Consulta la [Guía de Monitoreo FinOps, Guardrails y Respuesta a Incidentes](005-finops-incident-response-and-guardrails.md) para el runbook completo de escalamiento.
* **Evidencia Visual (Tablero Rich de SLA Gates + Payload JSON Slack/Teams):**
  ![Evidencia Paso 14A — Ejecución de FinOps Guardrails en Terminal](assets/walkthrough/step-14a-finops-guardrails-rich.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Este es nuestro "sistema de alarma temprana" para Finanzas y Operaciones. El motor evalúa los 4 acuerdos de nivel de servicio (SLAs) y nos muestra en la tabla que, aunque la varianza neta (`$3,591.44 USD`) está bajo el límite de `$10,000 USD` (`INFO OK`), se dispararon **3 alertas `WARNING`**: la tasa de automatización cayó al **70.47%** (frente al 80% deseado), hay **41 operaciones huérfanas** (`$76,411.79` en riesgo por webhooks no confirmados) y el **7.93%** de las transacciones sufrió sobrecargo de comisiones (`$15,265.17` en riesgo), indicando qué acción operativa debe tomar cada equipo.

  ![Evidencia Paso 14B — Payload Multi-Canal Slack Block Kit y Teams Adaptive Card](assets/walkthrough/step-14b-finops-webhook-payload.png)
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Para que nadie tenga que estar mirando una consola para enterarse de un problema financiero, el motor genera este archivo JSON listo para enviarse automáticamente al canal de **Slack (`#finops-reconciliation-alerts`)** o **Microsoft Teams** de la empresa, con el resumen ejecutivo del incidente y botones interactivos para abrir el modelo de Excel o crear un ticket de guardia.

---

### Paso 15: Web Control Plane en FastAPI, Validación Pydantic v2 e Ingesta de Webhooks (`make stack/serve/api`)

* **Objetivo Técnico:** Iniciar el servidor web institucional en **FastAPI** (`bin/api`), explorar la documentación OpenAPI/Swagger interactiva y probar la ingesta en tiempo real de webhooks externos validados en Rust mediante contratos DTOs de **Pydantic v2**.
* **Comandos:**

  ```bash
  # 1. Iniciar el servidor API de FastAPI en el puerto 8000:
  make stack/serve/api API_PORT=8000
  # (O invocar directamente el entrypoint: ./bin/api --port 8000)

  # 2. En otra terminal, consultar el healthcheck del sistema:
  curl -s http://localhost:8000/api/v1/health | jq .

  # 3. Disparar una corrida analítica completa vía API REST:
  curl -s -X POST http://localhost:8000/api/v1/reconciliation/run | jq .

  # 4. Enviar un webhook de evento de liquidación de PayPal:
  curl -s -X POST http://localhost:8000/api/v1/webhooks/paypal \
    -H "Content-Type: application/json" \
    -d '{
      "event_id": "EVT-PP-PROD-001",
      "event_type": "PAYMENT.CAPTURE.COMPLETED",
      "transaction_id": "PP-TX-9901",
      "reference": "TX-100001",
      "amount_cents": 15000,
      "fee_cents": -450,
      "currency": "USD",
      "status": "COMPLETED",
      "timestamp": "2026-01-15T12:00:00Z"
    }' | jq .
  ```

* **Bajo el capó:**
  * **Swagger UI interactivo en `http://localhost:8000/docs`:** Expone documentación de esquema viva para todos los endpoints (`/reconciliation/run`, `/summary`, `/rankings`, `/audit-runs`, `/finops/guardrails`, `/reports/excel`, `/reports/rca-html` y `/webhooks/*`).
  * **Validación Rust en los Bordes:** Los payloads de PayPal y Wise se validan estrictamente mediante `PayPalWebhookPayloadDTO` y `WiseWebhookPayloadDTO`, rechazando con código HTTP 422 cualquier payload malformado o con discrepancias de comisiones.
  * **Persistencia Transaccional con Hash SHA-256:** Cada corrida ejecutada vía API se registra en la tabla `audit_runs` de PostgreSQL mediante `PostgresAuditAdapter`, o se almacena en el fallback inmutable `data/processed/audit_runs_history.parquet` si la base de datos relacional no está activa.
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Elevamos el motor de una herramienta puramente de consola a un servicio backend financiero interoperable. Los analistas y sistemas externos pueden ahora interactuar mediante APIs seguras para disparar conciliaciones, consultar estados de auditoría y enviar eventos en tiempo real sin requerir acceso SSH a los servidores.

---

### Paso 16: Despliegue Contenerizado Declarativo con Docker Compose y Profiles (`make stack/docker/up`)

* **Objetivo Técnico:** Desplegar el ecosistema financiero productivo de manera declarativa con **Docker Compose (`compose.yml`)** bajo el namespace `fintech-recon`, aprovechando los **Profiles** del SDLC (`dev`, `test`, `infra`, `full`) para alternar entre flujos de desarrollo local en el host y despliegues integrales contenerizados.
* **Comandos:**

  ```bash
  # Opción A: Modo Desarrollador Local (levanta solo db y floci para programar en el host):
  make stack/docker/dev

  # Opción B: Modo Stack Completo (levanta db, floci y la api contenerizada):
  make stack/docker/up

  # Verificar el estado de salud y puertos del cluster:
  make stack/docker/ps

  # Inspeccionar los logs en streaming del cluster:
  make stack/docker/logs

  # Detener y limpiar los contenedores al finalizar:
  make stack/docker/down
  ```

* **Bajo el capó:**
  * **Namespace de Proyecto:** Declarado con `name: fintech-recon`, aislando redes y volúmenes (`fintech-recon-net`, `fintech-recon-pgdata`, `fintech-recon-flocidata`).
  * **Servicios Agnósticos:**
    * **`db` (`postgres:16-alpine`):** Almacena de forma transaccional el libro contable y la tabla inmutable `audit_runs`, con comprobación de estado de salud (`pg_isready`).
    * **`floci` (`floci/floci-az:latest`):** Emula localmente los servicios de nube de Microsoft Azure (Azure Blob Storage para archivos Parquet y Key Vault para secretos) en el puerto `4577` (https://floci.io/az/).
    * **`api` (`python:3.11-alpine`):** Imagen multi-stage minimalista construida mediante `Dockerfile` optimizado, con usuario de sistema sin privilegios (`appuser`), montajes de volúmenes compartidos y conexión resiliente a PostgreSQL mediante DNS interno agnóstico `db:5432`.
  * **Perfiles SDLC:** La propiedad `profiles: ["dev", "test", "infra", "full"]` permite a ingenieros backend trabajar con bases de datos reales sin levantar la API en Docker cuando desean depurar código en local con `uv run python bin/api`.
  > 💡 **¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio):** Hemos empaquetado toda la arquitectura en una infraestructura lista para producción. Cualquier ingeniero o auditor puede clonar el repositorio y levantar el entorno completo con base de datos real y emulación de nube Azure en segundos mediante un solo comando, garantizando la paridad absoluta entre desarrollo local y despliegue empresarial.

---

## 🧹 Anexo Operativo: Limpieza y Reinicio del Ciclo (`Clean Slate`)

Aunque todos los casos de uso y adaptadores del proyecto son **idempotentes y sobrescriben automáticamente** los archivos de ciclos anteriores (`GenerateSyntheticDataCommand(clean_previous=True)`, `RunReconciliationCommand(clean_previous=True)`, `ExportExcelAuditCommand()`, `marimo export html -f` y `EvaluateFinOpsGuardrailsCommand()`), puedes ejecutar `make stack/clean` en cualquier momento para purgar todos los artefactos derivados antes de iniciar una demostración desde cero:

```bash
make stack/clean
```

---

## 🎯 Conclusión del Recorrido

Al completar los **16 pasos**, has validado la cadena de valor completa de un **Data Product de Grado de Producción (Production-Grade)**:

1. **Generación determinista e idempotente** con tipado estricto en *Minor Currency Units* (`BIGINT`).
2. **Ingesta y transformación analítica OLAP** en memoria con DuckDB (CTEs, `FULL OUTER JOIN` y Window Functions).
3. **Exposición dual para negocio y analítica:** Modelo financiero interactivo en Excel (`Fintech_Reconciliation_Audit_Model.xlsx`) y Dashboard Reactivo de Análisis de Causa Raíz en Marimo + Altair (`rca_dashboard.html`).
4. **Calidad de software verificable:** Pirámide de **63 pruebas automatizadas en 4 niveles** (Unitarias, Integración, BDD Gherkin y E2E Subprocess) con 100% de precisión frente al Ground Truth.
5. **Observabilidad FinOps y Alertas Proactivas:** Guardrails automatizados de umbrales SLA con despacho de payloads para Slack/Teams/WhatsApp y compuerta en CI/CD.
6. **Web Control Plane & API de Webhooks:** Servidor RESTful de alto rendimiento en FastAPI con validación estricta en Rust (Pydantic v2) y documentación OpenAPI viva en `/docs`.
7. **Persistencia Transaccional con Hash SHA-256:** Auditoría inmutable en PostgreSQL (`audit_runs`) con contingencia automática a Parquet.
8. **Contenerización Declarativa & Emulación Cloud:** Despliegue con Docker Compose (`compose.yml`), imágenes Alpine Linux y emulador Azure **Floci** (`floci/floci-az:latest`).
9. **Empaquetado de contenido técnico** listo para exhibición en portafolio web y redes profesionales.

---

## 📚 Siguientes Pasos de Lectura

* **Paso 2:** [002 - Guía del Modelo de Auditoría Financiera en Excel](002-excel-audit-guide.md): Diccionario de celdas, convenciones contables GAAP/IFRS, fórmulas dinámicas y matriz de anomalías.
* **Paso 3:** [003 - Preguntas de Negocio e Insights para el CFO](003-cfo-business-questions-and-insights.md): Interpretación estratégica para el CFO, análisis de causa raíz de fugas de capital y playbook con SLAs.
* **Paso 4:** [004 - Guía de Uso y Anatomía Bloque a Bloque del Dashboard RCA Interactivo](004-rca-dashboard-usage-guide.md): Especificación técnica, capturas de los 8 bloques en `http://localhost:2718/` y lectura operativa de negocio.
* **Paso 5:** [005 - Guía de Monitoreo FinOps, Guardrails y Respuesta a Incidentes](005-finops-incident-response-and-guardrails.md): Matriz de los 4 SLA Gates, payloads de alerta y protocolo de escalamiento operativo.
* **Paso 6:** [006 - Arquitectura de Sistemas, Bounded Contexts y Blueprint de Solución](006-architecture-and-solution-design.md): Bounded Context `Financial Reconciliation & Settlement Audit`, diagramas C4 y Data Flow, Blueprint animado y especificación DX.
