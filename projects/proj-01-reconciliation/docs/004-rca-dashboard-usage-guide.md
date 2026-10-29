# 004 — Guía de Uso y Anatomía Bloque a Bloque: Dashboard Interactivo RCA (`http://localhost:2718`) 🔍

> **Archivo fuente (Notebook Reactivo):** [`../src/reconciliation/interfaces/web/marimo/reconciliation_rca.py`](../src/reconciliation/interfaces/web/marimo/reconciliation_rca.py)  
> **Servidor interactivo local:** `http://localhost:2718/`  
> **Exportación HTML autocontenida:** [`showcase/rca_dashboard.html`](showcase/rca_dashboard.html)  
> **Roadmap de referencia:** [`docs/roadmap/006-interactive-root-cause-analysis-dashboard.md`](../../../docs/roadmap/006-interactive-root-cause-analysis-dashboard.md)

---

## 1. Requisitos Previos y Modos de Ejecución

| Dependencia | Versión Mínima | Rol en el Dashboard |
| :--- | :--- | :--- |
| **Python** | `3.11+` | Runtime con soporte de tipado estricto |
| **uv** | `0.4+` | Aprovisionamiento determinista del entorno `.venv` |
| **marimo** | `0.9.0+` | Motor de grafo reactivo DAG en Python puro (`http://localhost:2718`) |
| **duckdb** | `1.1.0+` | Consultas OLAP vectorizadas en memoria sobre Parquet |
| **altair** | `5.0+` | Visualizaciones declarativas interactivas (Vega-Lite) |
| **polars** | `1.10.0+` | Transformación columnar de alta velocidad |

### 1.1 Levantar el Servidor Interactivo en `http://localhost:2718/`

```bash
# Mediante el target canónico agnóstico del Makefile:
make stack/serve PORT=2718

# O invocando directamente Marimo en modo Edición (para trabajar bloque a bloque) o Aplicación:
uv run marimo edit projects/proj-01-reconciliation/src/reconciliation/interfaces/web/marimo/reconciliation_rca.py --port 2718
uv run marimo run projects/proj-01-reconciliation/src/reconciliation/interfaces/web/marimo/reconciliation_rca.py --port 2718
```

### 1.2 Exportar como Aplicación Web Estática (`rca_dashboard.html`)

```bash
# Mediante el sub-target canónico agnóstico:
make stack/export/html

# O invocando directamente Marimo export:
uv run python -m marimo export html \
  projects/proj-01-reconciliation/src/reconciliation/interfaces/web/marimo/reconciliation_rca.py \
  -o projects/proj-01-reconciliation/docs/showcase/rca_dashboard.html \
  --no-include-code -f
```

> ℹ️ **Diferencia entre el Servidor Reactivo (`http://localhost:2718`) y el Reporte HTML Estático (`rca_dashboard.html`):**
> - **En `http://localhost:2718/` (`make stack/serve`):** Hay un proceso Python + DuckDB activo en segundo plano; al cambiar un filtro desplegable o mover el slider, DuckDB vuelve a ejecutar el SQL parametrizado en vivo.
> - **En `rca_dashboard.html` (`open projects/proj-01-reconciliation/docs/showcase/rca_dashboard.html`):** Es un archivo HTML estático autocontenido que **no requiere ningún *live server* para visualizarse**. Oculta las celdas de código (`--no-include-code`), mantiene la interactividad Vega-Lite de los gráficos Altair (tooltips, zoom/pan) y muestra la instantánea global de las **1,500 transacciones** (los recortes individuales de esta vista limpia exportada también están disponibles en `docs/assets/walkthrough/rca-html-01..06.png`).

---

## 2. Recorrido Bloque a Bloque (`http://localhost:2718/` y `rca_dashboard.html`)

A diferencia de Jupyter (donde ejecutar celdas en desorden produce estado oculto e inconsistente), **Marimo** organiza [`reconciliation_rca.py`](../src/reconciliation/interfaces/web/marimo/reconciliation_rca.py) como un **grafo acíclico dirigido (DAG) de 8 bloques funcionales**. A continuación se detalla para cada bloque:
1. **Especificación Técnica:** Qué hacen las celdas bajo el capó.
2. **Evidencia Visual Real:** Captura real del entorno de edición en `http://localhost:2718/` y de las salidas renderizadas en la vista de aplicación / `rca_dashboard.html`.
3. **Lectura Canónica y de Negocio (Traducido a Humano):** Qué estamos viendo en pantalla y qué logramos operativamente.

---

### Bloque 1: Inicialización del Motor OLAP en Memoria y Entorno Reactivo (`http://localhost:2718/`)

#### 1. Especificación Técnica
- **Celdas del DAG:** Celdas 1 a 3 (`_()`, `_(Path, duckdb, mo)`, `_(header, mo)`).
- **Lógica de Ingeniería:**
  - Importa las librerías núcleo (`altair`, `duckdb`, `marimo`, `polars`).
  - Verifica si existe `data/processed/reconciled_movements.parquet`; si no existe (por ejemplo, tras una limpieza de ciclo previo), invoca automáticamente `build_container().run_reconciliation_handler.handle(RunReconciliationCommand(...))` para construirlo desde los datos crudos.
  - Inicializa una conexión analítica `duckdb.connect(database=":memory:")` y define el banner institucional Markdown (`header`).

#### 2. Captura Visual Real del Modo Edición (`http://localhost:2718/` con `make stack/serve`)
![Bloque 1 — Entorno de edición reactiva del notebook en http://localhost:2718](assets/walkthrough/rca-marimo-edit-localhost-2718.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** Esta captura muestra lo que aparece al abrir `http://localhost:2718/` tras ejecutar `make stack/serve PORT=2718` (`marimo edit`). Es el "encendido del tablero de control" visto desde adentro del notebook: abre directamente el archivo maestro de **1,500 movimientos ya conciliados** en la memoria de la computadora con DuckDB y cuenta con un seguro automático que reconstruye el archivo Parquet si alguien lo borró por error. Desde los botones flotantes de la esquina inferior derecha se pueden ejecutar las celdas (`▷`) o pulsar el icono de grilla (**Preview as app / `⌘.`**) para ocultar el código y pasar a la vista limpia de aplicación que se muestra en los bloques siguientes.

---

### Bloques 2 y 3: Cabecera Institucional, Filtros Reactivos UI y 6 Tarjetas KPI Ejecutivas

#### 1. Especificación Técnica
- **Celdas del DAG (Bloque 2 — Controles Reactivos):** Celdas 4 y 5 (`_(conn, mo, parquet_path)`, `_(filters_callout)`).
  - Ejecuta tres consultas `SELECT DISTINCT` sobre el archivo Parquet en DuckDB para poblar dinámicamente los menús desplegables sin valores hardcodeados:
    - `provider_filter`: `ALL`, `PAYPAL`, `WISE`.
    - `status_filter`: `ALL` y las 6 categorías (`EXACT_MATCH`, `FX_SLIPPAGE`, `FEE_DRIFT`, `SETTLEMENT_LAG`, `ORPHAN_LEDGER`, `ORPHAN_PROVIDER`).
    - `currency_filter`: `ALL`, `ARS`, `EUR`, `GBP`, `USD`.
  - Define el control deslizante `min_variance_slider = mo.ui.slider(start=0, stop=5000, step=50, value=0)` para simular umbrales de materialidad ("What-If").
- **Celdas del DAG (Bloque 3 — Filtrado SQL + KPIs):** Celdas 6 a 8 (`filtered_df`, `kpi_cards`).
  - Cada vez que el usuario modifica un filtro en vivo, la Celda 6 re-ensambla la cláusula `WHERE` en SQL (`ABS(gross_variance) >= min_variance_slider.value AND ...`) y ejecuta `conn.query(query).pl()` generando el DataFrame reactivo `filtered_df`.
  - La Celda 7 calcula sobre `filtered_df` las **6 métricas ejecutivas** renderizadas con `mo.stat`:
    1. `Registros Seleccionados`: **`1,500`** (`Transacciones en filtro actual`)
    2. `Tasa STP Reactiva`: **`70.5%`** (`1057 de 1500 cuadradas` sin intervención humana)
    3. `Anomalías / Discrepancias`: **`443`** (`Excepciones de auditoría`)
    4. `Varianza Neta Filtrada`: **`$3,591.44`** (`Exposición agregada`)
    5. `Máx. Exposición Individual`: **`$3,473.55`** (`Mayor varianza absoluta`)
    6. `Anomalía Dominante`: **`SETTLEMENT_LAG`** (`Tipo más frecuente`)

#### 2. Captura Visual Real (`rca_dashboard.html` / Vista App)
![Bloques 2 y 3 — Cabecera Institucional, Filtros Reactivos y 6 Tarjetas KPI](assets/walkthrough/rca-html-01-header-filters-kpis.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** Esta es la primera vista al abrir `rca_dashboard.html` (o al activar la Vista de Aplicación `⌘.` en `http://localhost:2718/`). Arriba aparece la botonera de mando del auditor (`Filtros Reactivos de Investigación`) para filtrar por pasarela, estado, divisa o umbral de varianza en dólares. Inmediatamente debajo vemos el "termómetro financiero" instantáneo para el CFO o Gerente de Tesorería: de las **1,500 operaciones**, el **70.5% (`1,057` pagos)** pasó limpio de forma automática (*Tasa STP*), pero existen **443 operaciones con discrepancias** que suman un descalce neto de **`$3,591.44 USD`**, con una exposición máxima individual de **`$3,473.55 USD`** y siendo **`SETTLEMENT_LAG`** la anomalía más frecuente.

---

### Bloque 4: Módulo 1 — Deslizamiento Cambiario (`FX_SLIPPAGE`)

#### 1. Especificación Técnica
- **Celdas del DAG:** Celdas 9 y 10 (`fx_module`).
- **Lógica de Ingeniería:**
  - Filtra `audit_status == 'FX_SLIPPAGE'` y calcula en Polars el ratio `implicit_fx_rate = provider_gross / ledger_amount` junto con la magnitud `abs_variance = ABS(gross_variance)`.
  - Construye un gráfico de dispersión interactivo (*bubble scatter plot*) en **Altair** donde el eje X es la tasa implícita aplicada, el eje Y y el tamaño de la burbuja representan los dólares de desvío, y el color distingue entre `PAYPAL` (violeta) y `WISE` (cian).

#### 2. Captura Visual Real (`rca_dashboard.html` / Vista App)
![Bloque 4 — Módulo 1: Dispersión de FX Slippage](assets/walkthrough/rca-html-02-module1-fx-slippage.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** Cuando vendemos o transferimos dinero entre distintas monedas (USD, EUR, GBP, ARS), la pasarela de pagos aplica un tipo de cambio. Aquí vemos las columnas de burbujas que se apartan de la paridad (`±0.95` y `±1.05`): cuantifican una **fuga agregada por deslizamiento cambiario de `$1,700.87 USD` sobre `98` transacciones** afectadas entre PayPal y Wise. Cuanto más grande y más alta es la burbuja, mayor es el impacto en dólares de esa operación puntual.

---

### Bloque 5: Módulo 2 — Auditoría de Tarifas de Pasarela (`FEE_DRIFT`)

#### 1. Especificación Técnica
- **Celdas del DAG:** Celdas 11 y 12 (`fee_module`).
- **Lógica de Ingeniería:**
  - Calcula el porcentaje real de comisión cobrada por cada transacción: `fee_pct = ABS(provider_fee) / ABS(provider_gross) * 100`.
  - Superpone tres capas en Altair (`hist + threshold_rule + threshold_label`): el histograma de frecuencias por proveedor, la línea vertical roja punteada en `x = 5.0%` (`Umbral 5%`, tope máximo contractual) y el conteo automático de violaciones (`fee_pct > 5.0`).

#### 2. Captura Visual Real (`rca_dashboard.html` / Vista App)
![Bloque 5 — Módulo 2: Histograma de Comisiones vs Umbral del 5%](assets/walkthrough/rca-html-03-module2-fee-drift.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** Por contrato, ninguna pasarela debería cobrarnos más del **5.0% de comisión** (la línea vertical roja punteada `Umbral 5%`). En el gráfico vemos que la gran mayoría de las operaciones están a la izquierda de la línea roja (Wise cobrando ~0.5%–1.5% en color cian y PayPal cobrando ~3.0%–4.0% en color violeta). Sin embargo, a la derecha de la línea roja aparece un segundo grupo de barras entre el **6.5% y el 8.0%**: son exactamente **`120` transacciones que superan el umbral contractual del `5.0%` sobre un total de `1,459` registros con fee calculable**. Este bloque entrega la prueba estadística lista para reclamar la devolución de esas sobrecargas tarifarias.

---

### Bloque 6: Módulo 3 — Cuello de Botella Operativo (`SETTLEMENT_LAG`)

#### 1. Especificación Técnica
- **Celdas del DAG:** Celdas 13 y 14 (`lag_module`).
- **Lógica de Ingeniería:**
  - Extrae el día de la semana del timestamp de liquidación (`dt.weekday()`) y etiqueta cada movimiento como **Día Hábil** (lunes a viernes, color cian) o **Fin de Semana** (sábado y domingo, color naranja).
  - Grafica la distribución de `lag_hours` con una regla vertical roja en el **`SLA 72h`** y calcula la mediana de demora junto con el volumen retenido en días no hábiles.

#### 2. Captura Visual Real (`rca_dashboard.html` / Vista App)
![Bloque 6 — Módulo 3: Distribución de Horas de Retraso y Efecto Fin de Semana](assets/walkthrough/rca-html-04-module3-settlement-lag.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** No todas las diferencias son pérdidas de dinero; muchas veces el dinero simplemente "viene lento en el camino". En este gráfico vemos cuánto tardan en acreditarse los fondos: la torre alta de la izquierda son los pagos normales que se acreditan con una **mediana de retraso de `0.5h`**. Pero la cola extendida hacia la derecha (entre **25 y 75 horas**, acercándose a la línea roja de **`SLA 72h`**) corresponde a pagos demorados, y el desglose por color revela que **`470` transacciones caen en fin de semana / feriado** (potencial cuello de botella bancario). Esto evita que Contabilidad dé por perdido un dinero que solo está retenido por el corte horario bancario (*cut-off*).

---

### Bloque 7: Módulo 4 — Diagnóstico de Pérdida de Eventos (`ORPHAN_LEDGER` / `ORPHAN_PROVIDER`)

#### 1. Especificación Técnica
- **Celdas del DAG:** Celdas 15 y 16 (`orphan_module`).
- **Lógica de Ingeniería:**
  - Aísla los registros donde falla el cruce bidireccional (`FULL OUTER JOIN`): `ORPHAN_LEDGER` (existe en nuestro libro contable pero no en el banco) y `ORPHAN_PROVIDER` (aparece cobrado en la pasarela pero no en nuestro sistema).
  - Combina en un layout horizontal `mo.hstack` (proporción 3:1) una serie temporal diaria por fecha de evento y un gráfico de anillo (*donut chart*) con la proporción de incidencias por proveedor.

#### 2. Captura Visual Real (`rca_dashboard.html` / Vista App)
![Bloque 7 — Módulo 4: Serie Temporal y Anillo de Eventos Huérfanos](assets/walkthrough/rca-html-05-module4-orphan-diagnostics.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** Este es el bloque más crítico para Ingeniería de Plataforma y Auditoría: detecta **`80` transacciones huérfanas con una exposición neta de `$1,890.57 USD`**. Las barras naranjas (**`ORPHAN_LEDGER`**) son transacciones registradas en el libro interno sin confirmación del proveedor; las barras rojas (**`ORPHAN_PROVIDER`**) son cobros reportados por la pasarela sin registro interno (por ejemplo, caída de un *webhook*). Verlos agrupados por fecha (`Fri 02` a `Tue 13`) junto al anillo de **Distribución por Proveedor** permite correlacionar incidentes técnicos con días y pasarelas específicas.

---

### Bloque 8: Tabla Dinámica de Auditoría y Exportador CSV para Compliance

#### 1. Especificación Técnica
- **Celdas del DAG:** Celdas 17 a 20 (`table_view`, `export_section`).
- **Lógica de Ingeniería:**
  - Filtra todas las transacciones anómalas (`audit_status != 'EXACT_MATCH'`) dentro de la selección activa (`443` registros) y proyecta las 200 de mayor varianza absoluta en un componente interactivo `mo.ui.table` con paginación de 15 filas por vista.
  - La Celda 19 serializa en memoria el subconjunto filtrado completo a bytes UTF-8 (`anomalies_for_export.write_csv().encode("utf-8")`) y construye el botón `mo.download` (`⬇️ Descargar 443 anomalías filtradas (.csv)`).

#### 2. Captura Visual Real (`rca_dashboard.html` / Vista App)
![Bloque 8 — Tabla Interactiva de Anomalías y Botón de Descarga CSV](assets/walkthrough/rca-html-06-table-and-csv-export.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** Después de analizar la causa raíz en los gráficos anteriores, el auditor cuenta con la **Tabla de Anomalías Filtradas (443 registros, mostrando 200)** ordenada por severidad monetaria (encabezada por `TX-101285` con `$3,473.55 USD` y `TX-100171` con `$3,451.75 USD`) y con el bloque **📥 Exportador de Evidencias para Compliance**, cuyo botón **`⬇️ Descargar 443 anomalías filtradas (.csv)`** descarga al instante la planilla limpia de evidencias para reclamos bancarios o ajustes de tesorería.

---

## 3. Flujo Operativo Recomendado en 5 Pasos

1. **Abrir el entorno interactivo (`http://localhost:2718/`):** Ejecutar `uv run marimo edit projects/proj-01-reconciliation/src/reconciliation/interfaces/web/marimo/reconciliation_rca.py`.
2. **Acotar el universo en el Bloque 2:** Seleccionar el proveedor (`PAYPAL` o `WISE`) y mover el slider de varianza mínima para aislar los casos de mayor exposición monetaria.
3. **Diagnosticar el impacto en el Bloque 3:** Verificar en las 6 tarjetas KPI cuánto dinero representa el subconjunto filtrado.
4. **Inspeccionar la causa raíz en los Bloques 4 a 7:** Confirmar si el desvío proviene de tipo de cambio (`FX_SLIPPAGE`), sobrecargo de tarifa (`FEE_DRIFT`), demora de fin de semana (`SETTLEMENT_LAG`) o caída de webhooks (`ORPHAN`).
5. **Extraer la evidencia en el Bloque 8:** Descargar `rca_anomalies_export.csv` para adjuntar al ticket de reclamo o ajuste de tesorería.

---

## 4. Documentos Relacionados

- [001 — Walkthrough / Golden Path en 14 Pasos](001-walkthrough.md)
- [002 — Guía del Modelo de Auditoría en Excel](002-excel-audit-guide.md)
- [003 — Preguntas de Negocio e Insights para el CFO](003-cfo-business-questions-and-insights.md)
- [005 — Guía de Monitoreo FinOps, Guardrails y Respuesta a Incidentes](005-finops-incident-response-and-guardrails.md)
