# Walkthrough / Golden Path: Proyecto 01 — Conciliación Financiera Multi-Fuente

**Dominio:** Fintech & Cross-border Payments  
**Stack Principal:** DuckDB, SQL (OLAP Window Functions), Python 3.11+, Polars, Parquet, Excel Avanzado  
**Audiencia:** Senior Backend Engineers, Analytics Engineers, Data Analysts & Auditors  

Esta guía documenta el **recorrido dorado (Golden Path)** en 10 pasos secuenciales e idempotentes para clonar, configurar, ejecutar, auditar y verificar de punta a punta el motor de conciliación y todos sus entregables.

---

## 🗺️ Índice Secuencial de Pasos

1. [Paso 1: Clonación del Repositorio y Configuración de Entorno con `uv`](#paso-1-clonación-del-repositorio-y-configuración-de-entorno-con-uv)
2. [Paso 2: Verificación de Integridad y Estándares con Linter y Smoke Tests](#paso-2-verificación-de-integridad-y-estándares-con-linter-y-smoke-tests)
3. [Paso 3: Generación Determinista de Datasets Sintéticos (Minor Currency Units)](#paso-3-generación-determinista-de-datasets-sintéticos-minor-currency-units)
4. [Paso 4: Validación Unitaria del Generador y Consistencia de Ground Truth](#paso-4-validación-unitaria-del-generador-y-consistencia-de-ground-truth)
5. [Paso 5: Ejecución del Motor Analítico DuckDB (CTEs & Window Functions)](#paso-5-ejecución-del-motor-analítico-duckdb-ctes--window-functions)
6. [Paso 6: Auditoría Interactiva y Exploración Ad-Hoc en DuckDB CLI](#paso-6-auditoría-interactiva-y-exploración-ad-hoc-en-duckdb-cli)
7. [Paso 7: Generación Automatizada del Modelo de Auditoría en Excel](#paso-7-generación-automatizada-del-modelo-de-auditoría-en-excel)
8. [Paso 8: Inspección y Validación del Modelo en Excel](#paso-8-inspección-y-validación-del-modelo-en-excel)
9. [Paso 9: Ejecución Integral de la Batería de Pruebas Automatizadas](#paso-9-ejecución-integral-de-la-batería-de-pruebas-automatizadas)
10. [Paso 10: Auditoría de Entregables del Content Engine (CMS & Redes)](#paso-10-auditoría-de-entregables-del-content-engine-cms--redes)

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
  ```
* **Bajo el capó:** `uv` lee el archivo `uv.lock` y `pyproject.toml`, crea el directorio `.venv/` aislado e instala las versiones exactas de las librerías analíticas (`duckdb`, `polars`, `openpyxl`, `pytest` y `ruff`) sin requerir compiladores locales ni interferir con la versión global de Python.
* **Placeholder de Evidencia:**
  > 📸 **Evidencia Paso 1:** [Insertar captura de pantalla de la terminal con la salida exitosa del comando `uv sync` confirmando el entorno virtual aprovisionado]

---

### Paso 2: Verificación de Integridad y Estándares con Linter y Smoke Tests

* **Objetivo Técnico:** Comprobar que el espacio de trabajo cumple con los estándares estrictos de estilo de código (PEP 8, longitud $\le 100$ caracteres) y ejecutar los tests preliminares de arquitectura.
* **Comandos:**
  ```bash
  # 1. Validar linter y formateador
  uv run ruff check .

  # 2. Ejecutar smoke test de la capa shared
  uv run pytest shared/tests/test_shared_smoke.py -v
  ```
* **Bajo el capó:** Ruff analiza el AST completo de los módulos de Python en milisegundos comprobando imports no utilizados y convenciones de tipado estricto. Pytest comprueba que la estructura base de `shared/` (`generators`, `models`, `db`, `utils`) está inicializada correctamente.
* **Placeholder de Evidencia:**
  > 📸 **Evidencia Paso 2:** [Insertar captura de pantalla de terminal con `All checks passed!` de Ruff y el smoke test pasando en verde]

---

### Paso 3: Generación Determinista de Datasets Sintéticos (Minor Currency Units)

* **Objetivo Técnico:** Producir 1,500 transacciones deterministas del libro contable interno (*Core Ledger*) y sus extractos correspondientes de *PayPal* y *Wise*, inyectando 6 anomalías de conciliación controladas.
* **Comando:**
  ```bash
  uv run python shared/generators/reconciliation_generator.py
  ```
* **Bajo el capó:**
  1. Fija la semilla aleatoria `seed=42` para garantizar 100% de reproducibilidad en cualquier máquina.
  2. Modela importes financieros exclusivamente como enteros en céntimos (`amount_cents: BIGINT`), erradicando los desvíos numéricos por redondeo de coma flotante IEEE 754.
  3. Proyecta cada transacción hacia extractos externos aplicando lógica de comisiones y desfases:
     - `EXACT_MATCH` (~70%): Liquidación exacta sin desvíos.
     - `SETTLEMENT_LAG` (~10%): Liquidación diferida entre 24 y 72 horas.
     - `FEE_DRIFT` (~8%): Deducción de comisiones imprevistas no contempladas en el checkout.
     - `FX_SLIPPAGE` (~7%): Variaciones en el tipo de cambio entre cotización y liquidación neta.
     - `ORPHAN_LEDGER` (~3%): Venta registrada internamente pero sin extracto bancario.
     - `ORPHAN_PROVIDER` (~2%): Cobro en pasarela sin registro contable interno.
  4. Exporta los datos crudos a `projects/proj-01-reconciliation/data/raw/` en formato dual (CSV y Parquet) junto con el dataset de validación `reconciliation_ground_truth.parquet`.
* **Placeholder de Evidencia:**
  > 📸 **Evidencia Paso 3:** [Insertar captura de pantalla de la terminal mostrando la generación de 1,500 registros y la creación de los 8 archivos Parquet/CSV en `data/raw/`]

---

### Paso 4: Validación Unitaria del Generador y Consistencia de Ground Truth

* **Objetivo Técnico:** Verificar estadísticamente que las distribuciones de anomalías, la ausencia de nulos críticos y los contratos de datos Polars cumplen los requerimientos.
* **Comando:**
  ```bash
  uv run pytest shared/tests/test_reconciliation_generator.py -v
  ```
* **Bajo el capó:** Pytest ejecuta 3 pruebas unitarias exhaustivas:
  - `test_generator_reproducibility`: Valida que dos ejecuciones sucesivas con la misma semilla produzcan dataframes idénticos bit a bit.
  - `test_generator_output_schemas`: Inspecciona las columnas y dtypes de Polars (`Int64`, `Utf8`, `Datetime`).
  - `test_ground_truth_distribution`: Verifica que las 6 clases de anomalía se encuentren dentro de las tolerancias porcentuales configuradas.
* **Placeholder de Evidencia:**
  > 📸 **Evidencia Paso 4:** [Insertar captura de pantalla de terminal con los 3 tests de `test_reconciliation_generator.py` en estado `PASSED`]

---

### Paso 5: Ejecución del Motor Analítico DuckDB (CTEs & Window Functions)

* **Objetivo Técnico:** Ejecutar el pipeline de conciliación analítica en memoria procesando los archivos Parquet directamente y contrastar los resultados clasificados contra la verdad fundamental (*Ground Truth*).
* **Comando:**
  ```bash
  uv run python projects/proj-01-reconciliation/src/run_sql_reconciliation.py
  ```
* **Bajo el capó:**
  1. DuckDB inicializa un contexto OLAP en memoria sin necesidad de levantar un servidor PostgreSQL.
  2. Ejecuta la consulta declarativa `projects/proj-01-reconciliation/sql/reconcile_movements.sql`:
     - **CTEs de Normalización:** Estandariza esquemas dispares de PayPal y Wise bajo una interfaz unificada.
     - **`FULL OUTER JOIN`:** Realiza un pareo bidireccional sobre `tx_ref`, aislando transacciones huérfanas en ambos extremos.
     - **Clasificador Multicondicional:** Aplica las reglas de negocio para catalogar cada movimiento en una de las 6 categorías.
     - **Window Functions:** Calcula en una sola pasada:
       - `SUM(gross_variance_cents) OVER (PARTITION BY currency ORDER BY event_timestamp)`: Varianza acumulada histórica por divisa (*running total*).
       - `SUM(...) OVER (PARTITION BY provider)`: Conteo acumulado de incidencias por pasarela.
       - `DENSE_RANK() OVER (PARTITION BY currency ORDER BY ABS(gross_variance_cents) DESC)`: Priorización y ranking de desvíos críticos.
  3. Exporta el dataset final particionado a `projects/proj-01-reconciliation/data/processed/reconciled_movements.parquet`.
  4. Compara fila por fila `audit_status` vs `reconciliation_ground_truth.parquet`.
* **Placeholder de Evidencia:**
  > 📸 **Evidencia Paso 5:** [Insertar captura de pantalla de la terminal mostrando el reporte: `Validación contra Ground Truth: 1500/1500 (100.00% coincidencia)`]

---

### Paso 6: Auditoría Interactiva y Exploración Ad-Hoc en DuckDB CLI

* **Objetivo Técnico:** Realizar consultas interactivas ad-hoc sobre el archivo Parquet procesado para analizar la distribución agregada de varianzas monetarias.
* **Comando:**
  ```bash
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
  ```
  > ℹ️ El paquete Python `duckdb` no incluye el ejecutable CLI; por eso se invoca el módulo desde Python. Alternativa: `brew install duckdb` y usar `duckdb -c "..."`.
* **Bajo el capó:** DuckDB aprovecha su motor de ejecución vectorizado para escanear únicamente las columnas `audit_status` y `gross_variance_cents` del archivo Parquet en disco, agregando métricas en milisegundos y mostrando la salida tabular en consola.
* **Placeholder de Evidencia:**
  > 📸 **Evidencia Paso 6:** [Insertar captura de pantalla de la terminal con la tabla ASCII de DuckDB mostrando el desglose por `audit_status` y varianza total]

---

### Paso 7: Generación Automatizada del Modelo de Auditoría en Excel

* **Objetivo Técnico:** Construir mediante código el libro `.xlsx` interactivo para equipos de finanzas y operaciones, inyectando fórmulas vivas, tarjetas KPI y formato condicional semafórico.
* **Comando:**
  ```bash
  uv run python projects/proj-01-reconciliation/src/generate_excel_audit.py
  ```
* **Bajo el capó:**
  1. Carga una muestra representativa de 100 transacciones con Polars.
  2. Utiliza `openpyxl` para crear y estilizar dos pestañas:
     - `Executive Summary`: 5 tarjetas KPI superiores con fórmulas dinámicas (`COUNTA`, `COUNTIF`, `SUM`) y la tabla de resumen `Audit Status Breakdown`.
     - `Ledger Reconciliation`: Matriz detallada con fórmulas vivas de cruce (`H + I` para neto de proveedor, `E - H` para varianza) y fórmula anidada `IF` para cálculo reactivo del estado de auditoría.
  3. Aplica estilos tipográficos institucionales (Navy `#1F4E79`, fondos alternos, bordes contables dobles) y reglas de formato condicional (verde suave para `EXACT_MATCH`, rojo suave para `ORPHAN_LEDGER`, ámbar para `FEE_DRIFT` y `FX_SLIPPAGE`).
  4. Guarda el archivo en `projects/proj-01-reconciliation/deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx`.
* **Placeholder de Evidencia:**
  > 📸 **Evidencia Paso 7:** [Insertar captura de pantalla de la terminal con el mensaje de confirmación: `Modelo de auditoría generado exitosamente en: .../Fintech_Reconciliation_Audit_Model.xlsx`]

---

### Paso 8: Inspección y Validación del Modelo en Excel

* **Objetivo Técnico:** Abrir y verificar visualmente en la aplicación de hoja de cálculo la reactividad de las fórmulas, la integridad de las tarjetas KPI y el semáforo de auditoría.
* **Comando:**
  ```bash
  open projects/proj-01-reconciliation/deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx
  ```
* **Bajo el capó:** El motor de cálculo de Microsoft Excel / Apple Numbers / LibreOffice evalúa dinámicamente las fórmulas:
  - Celda **B5** (`Total Core Ledger Records`): `=COUNTA('Ledger Reconciliation'!A4:A103)` $\rightarrow$ evalúa a `100`.
  - Celda **C5** (`Matched Records`): `=COUNTIF('Ledger Reconciliation'!L4:L103, "EXACT_MATCH")` $\rightarrow$ evalúa a transacciones cuadradas.
  - Celda **D5** (`Discrepancy / Orphan Count`): `=B5-C5` $\rightarrow$ evalúa a discrepancias pendientes de resolución.
  - Celda **E5** (`Net Ledger Cash Movement`): `=SUM('Ledger Reconciliation'!E4:E103)` $\rightarrow$ calcula el flujo neto de efectivo. Los valores negativos (egresos de fondos) se resaltan con fondo rosa pastel suave (`#FCE8E6`) y tipografía carmesí (`#C00000`).
  - Celda **F5** (`Net Reconciliation Variance`): `=SUM('Ledger Reconciliation'!K4:K103)` $\rightarrow$ varianza total acumulada entre el Ledger y las pasarelas.
  - Pestaña `Ledger Reconciliation`: Al modificar manualmente cualquier valor de proveedor o comisión, las celdas de varianza y estado reaccionan de inmediato con su correspondiente color de auditoría.
  > 📘 Para una explicación detallada de cada columna (A–M), convenciones contables y playbooks de acción, consulta la [Guía del Modelo de Auditoría en Excel](002-excel-audit-guide.md).
* **Placeholder de Evidencia:**
  > 📸 **Evidencia Paso 8:** [Insertar captura de pantalla de Microsoft Excel mostrando la pestaña Executive Summary con las 5 tarjetas KPI nítidas y la tabla de auditoría semafórica]

---

### Paso 9: Ejecución Integral de la Batería de Pruebas Automatizadas

* **Objetivo Técnico:** Validar la suite completa de pruebas unitarias y de integración del proyecto, asegurando 100% de cobertura funcional y ausencia de regresiones.
* **Comando:**
  ```bash
  uv run pytest -v
  ```
* **Bajo el capó:** Pytest descubre y ejecuta en paralelo los 8 casos de prueba:
  - `shared/tests/test_reconciliation_generator.py`: 3 tests de determinismo y distribución.
  - `shared/tests/test_shared_smoke.py`: 1 smoke test de arquitectura base.
  - `projects/proj-01-reconciliation/tests/test_reconciliation_smoke.py`: 1 smoke test de inicialización.
  - `projects/proj-01-reconciliation/tests/test_sql_reconciliation.py`: 2 tests de concordancia SQL vs Ground Truth (100% exacto) y consistencia de Window Functions.
  - `projects/proj-01-reconciliation/tests/test_excel_audit.py`: 1 test validando la presencia de fórmulas vivas (`COUNTA`, `COUNTIF`, `SUMIF`, `=B5-C5`) y formato condicional en el archivo generado.
* **Placeholder de Evidencia:**
  > 📸 **Evidencia Paso 9:** [Insertar captura de pantalla de la terminal con el reporte verde: `8 passed in ~1.00s`]

---

### Paso 10: Auditoría de Entregables del Content Engine (CMS & Redes)

* **Objetivo Técnico:** Auditar la presencia y formato de los derivados del *Content Engine Pipeline* diseñados para la divulgación técnica en el portfolio CMS y redes profesionales.
* **Comandos:**
  ```bash
  # 1. Listar estructura de entregables
  ls -R projects/proj-01-reconciliation/deliverables/
  ```
* **Bajo el capó:** Verifica la existencia de todos los activos de divulgación:
  - `deliverables/article.md`: Artículo técnico pilar de ~9 minutos para blog de ingeniería o CMS.
  - `deliverables/showcase/`:
    - `Fintech_Reconciliation_Audit_Model.xlsx`: Libro de auditoría descargable.
    - `portfolio-showcase.md`: Ficha técnica de presentación para el CMS con matriz de KPIs y diagrama Mermaid.
  - `deliverables/social-drafts/`:
    - `01-linkedin/`: Publicación técnica (`post.md`) y carpeta `visual/` con prompts y assets.
    - `02-x-carousel/`: Hilo de 6 tweets (`thread-and-slides.md`) y carpeta `visual/` con diseño de diapositivas.
    - `03-short-video/`: Guion de video vertical de 50s (`script.md`) y carpeta `visual/` con especificación de B-roll y mockup.
* **Placeholder de Evidencia:**
  > 📸 **Evidencia Paso 10:** [Insertar captura de pantalla del árbol de entregables o mockup de la ficha técnica renderizada en el CMS del portfolio]

---

## 🎯 Conclusión del Recorrido

Al completar los 10 pasos, has validado la cadena de valor completa de un **Data Product de Grado de Ingeniería**:
1. Generación determinista y tipado estricto con Minor Units.
2. Ingesta y transformación analítica OLAP en memoria con DuckDB.
3. Exposición de métricas tanto para analistas de negocio (Excel interactivo) como para pipelines de datos (Parquet).
4. Pruebas automatizadas continuas con 100% de coincidencia matemática.
5. Empaquetado de contenido técnico para divulgación y posicionamiento profesional.

---

## 📚 Siguientes Pasos de Lectura

* **Paso 2:** [002 - Guía del Modelo de Auditoría Financiera en Excel](002-excel-audit-guide.md): Diccionario de celdas, fórmulas dinámicas y matriz de anomalías.
* **Paso 3:** [003 - Preguntas de Negocio e Insights para el CFO](003-cfo-business-questions-and-insights.md): Interpretación estratégica para el CFO, análisis de causa raíz de fugas de capital y playbook con SLAs.

