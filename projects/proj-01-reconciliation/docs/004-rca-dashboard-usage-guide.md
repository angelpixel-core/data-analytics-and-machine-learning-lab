# 004 — Guía de Uso y Anatomía Bloque a Bloque: Dashboard Interactivo RCA (`http://localhost:2718`) 🔍

> **Archivo fuente (Notebook Reactivo):** [`../notebooks/reconciliation_rca.py`](../notebooks/reconciliation_rca.py)  
> **Servidor interactivo local:** `http://localhost:2718/`  
> **Exportación HTML autocontenida:** [`../deliverables/showcase/rca_dashboard.html`](../deliverables/showcase/rca_dashboard.html)  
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
uv run marimo edit projects/proj-01-reconciliation/notebooks/reconciliation_rca.py --port 2718
uv run marimo run projects/proj-01-reconciliation/notebooks/reconciliation_rca.py --port 2718
```

### 1.2 Exportar como Aplicación Web Estática (`rca_dashboard.html`)

```bash
# Mediante el sub-target canónico agnóstico:
make stack/export/html

# O invocando directamente Marimo export:
uv run python -m marimo export html \
  projects/proj-01-reconciliation/notebooks/reconciliation_rca.py \
  -o projects/proj-01-reconciliation/deliverables/showcase/rca_dashboard.html \
  --no-include-code -f
```

> ℹ️ **Diferencia entre el Servidor Reactivo (`http://localhost:2718`) y el Reporte HTML Estático (`rca_dashboard.html`):**
> - **En `http://localhost:2718/` (`make stack/serve`):** Hay un proceso Python + DuckDB activo en segundo plano; al cambiar un filtro desplegable o mover el slider, DuckDB vuelve a ejecutar el SQL parametrizado en vivo.
> - **En `rca_dashboard.html` (`open projects/proj-01-reconciliation/deliverables/showcase/rca_dashboard.html`):** Es un archivo HTML estático autocontenido que **no requiere ningún *live server* para visualizarse**. Oculta las celdas de código (`--no-include-code`), mantiene la interactividad Vega-Lite de los gráficos Altair (tooltips, zoom/pan) y muestra la instantánea global de las **1,500 transacciones** (los recortes individuales de esta vista limpia exportada también están disponibles en `docs/assets/walkthrough/rca-html-01..06.png`).

---

## 2. Recorrido Bloque a Bloque en `http://localhost:2718/`

A diferencia de Jupyter (donde ejecutar celdas en desorden produce estado oculto e inconsistente), **Marimo** organiza [`reconciliation_rca.py`](../notebooks/reconciliation_rca.py) como un **grafo acíclico dirigido (DAG) de 8 bloques funcionales**. A continuación se detalla para cada bloque:
1. **Especificación Técnica:** Qué hacen las celdas bajo el capó.
2. **Evidencia Visual del Bloque:** Captura real del bloque en `http://localhost:2718/`.
3. **Lectura Canónica y de Negocio (Traducido a Humano):** Qué estamos viendo en pantalla y qué logramos operativamente.

---

### Bloque 1: Inicialización del Motor OLAP en Memoria y Header Institucional

#### 1. Especificación Técnica
- **Celdas del DAG:** Celdas 1 a 3 (`_()`, `_(Path, duckdb, mo)`, `_(header)`).
- **Lógica de Ingeniería:**
  - Importa las librerías núcleo (`altair`, `duckdb`, `marimo`, `polars`).
  - Verifica si existe `data/processed/reconciled_movements.parquet`; si no existe (por ejemplo, tras una limpieza de ciclo previo), invoca automáticamente `build_container().run_reconciliation_handler.handle(RunReconciliationCommand(...))` para construirlo desde los datos crudos.
  - Inicializa una conexión analítica `duckdb.connect(database=":memory:")` y construye el banner institucional Markdown.

#### 2. Captura Visual del Bloque (`http://localhost:2718/`)
![Bloque 1 — Inicialización OLAP y Header Institucional](assets/rca-blocks/block-01-init-and-header.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** Este primer bloque es el "encendido del tablero de control". En lugar de obligar al analista financiero a conectarse a una base de datos pesada o configurar credenciales de servidor, el notebook abre directamente el archivo maestro de **1,500 movimientos ya conciliados** en la memoria de su computadora en apenas 4 milisegundos. Además, tiene un seguro automático: si alguien borró el archivo procesado por error, este bloque lo reconstruye solo antes de mostrar el título del reporte.

---

### Bloque 2: Controles e Hipótesis de Investigación Reactivos (Filtros UI)

#### 1. Especificación Técnica
- **Celdas del DAG:** Celdas 4 y 5 (`_(conn, mo, parquet_path)`, `_(filters_callout)`).
- **Lógica de Ingeniería:**
  - Ejecuta tres consultas `SELECT DISTINCT` sobre el archivo Parquet en DuckDB para poblar dinámicamente los menús desplegables sin valores hardcodeados:
    - `provider_filter`: `ALL`, `PAYPAL`, `WISE`.
    - `status_filter`: `ALL` y las 6 categorías (`EXACT_MATCH`, `FX_SLIPPAGE`, `FEE_DRIFT`, `SETTLEMENT_LAG`, `ORPHAN_LEDGER`, `ORPHAN_PROVIDER`).
    - `currency_filter`: `ALL`, `ARS`, `EUR`, `GBP`, `USD`.
  - Define el control deslizante `min_variance_slider = mo.ui.slider(start=0, stop=5000, step=50, value=0)` para simular umbrales de materialidad ("What-If").

#### 2. Captura Visual del Bloque (`http://localhost:2718/`)
![Bloque 2 — Controles e Hipótesis Reactivos](assets/rca-blocks/block-02-reactive-filters.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** Aquí vemos la botonera de mando del auditor. En una conciliación real con miles de operaciones, el equipo de Finanzas no revisa centavo por centavo: primero filtra por pasarela (por ejemplo, *"quiero ver solo Wise en Euros"*) o mueve la barra deslizante de **Varianza Mínima** (por ejemplo, a `$500 USD`) para ignorar diferencias menores y concentrarse únicamente en las fugas de dinero grandes que justifican abrir un reclamo bancario hoy mismo.

---

### Bloque 3: Motor de Filtrado SQL Reactivo y Tarjetas KPI Ejecutivas

#### 1. Especificación Técnica
- **Celdas del DAG:** Celdas 6 a 8 (`filtered_df`, `kpi_cards`).
- **Lógica de Ingeniería:**
  - Cada vez que el usuario toca un filtro en el Bloque 2, la Celda 6 re-ensambla la cláusula `WHERE` en SQL (`ABS(gross_variance) >= min_variance_slider.value AND ...`) y ejecuta `conn.query(query).pl()` generando el DataFrame reactivo `filtered_df`.
  - La Celda 7 calcula sobre `filtered_df` las **6 métricas ejecutivas** renderizadas con `mo.stat`:
    1. `Registros Seleccionados` (`1,500`)
    2. `Tasa STP Reactiva` (`70.5%` — porcentaje que concilia sin intervención humana)
    3. `Anomalías / Discrepancias` (`443` excepciones)
    4. `Varianza Neta Filtrada` (`$3,591.44 USD`)
    5. `Máx. Exposición Individual` (`$3,495.55 USD`)
    6. `Anomalía Dominante` (`SETTLEMENT_LAG`)

#### 2. Captura Visual del Bloque (`http://localhost:2718/`)
![Bloque 3 — Consulta SQL Reactiva y 6 Tarjetas KPI](assets/rca-blocks/block-03-sql-and-kpi-cards.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** Esta imagen muestra el "termómetro financiero" instantáneo para el CFO o Gerente de Tesorería. De un solo vistazo sabemos que de las **1,500 operaciones**, el **70.5% (`1,057` pagos)** pasó limpio de forma automática (*Tasa STP*), pero tenemos **443 operaciones con problemas** que suman un descalce neto de **`$3,591.44 USD`**. Además, nos avisa cuál es el caso individual más peligroso (**`$3,495.55 USD`** en una sola transacción) y cuál es el dolor de cabeza más repetido en este momento (**`SETTLEMENT_LAG`**, retrasos en la acreditación).

---

### Bloque 4: Módulo 1 — Deslizamiento Cambiario (`FX_SLIPPAGE`)

#### 1. Especificación Técnica
- **Celdas del DAG:** Celdas 9 y 10 (`fx_module`).
- **Lógica de Ingeniería:**
  - Filtra `audit_status == 'FX_SLIPPAGE'` y calcula en Polars el ratio `implicit_fx_rate = provider_gross / ledger_amount` junto con la magnitud `abs_variance = ABS(gross_variance)`.
  - Construye un gráfico de dispersión interactivo (*bubble scatter plot*) en **Altair** donde el eje X es la tasa implícita aplicada, el eje Y y el tamaño de la burbuja representan los dólares de desvío, y el color distingue entre `PAYPAL` (índigo) y `WISE` (cian).

#### 2. Captura Visual del Bloque (`http://localhost:2718/`)
![Bloque 4 — Módulo 1: Dispersión de FX Slippage](assets/rca-blocks/block-04-fx-slippage-module.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** Cuando vendemos o transferimos dinero entre distintas monedas (USD, EUR, GBP, ARS), la pasarela de pagos aplica un tipo de cambio. Si el tipo de cambio fuera exactamente el pactado, todos los puntos estarían en el centro (`1.00`). Aquí vemos dos columnas claras de burbujas a los lados (`0.95–0.96` a la izquierda y `1.04–1.05` a la derecha): son las **111 operaciones** donde PayPal o Wise nos liquidaron con un **4% a 5% de diferencia cambiaria**. Cuanto más grande y más alta es la burbuja, más dinero se desvió en esa operación puntual.

---

### Bloque 5: Módulo 2 — Auditoría de Tarifas de Pasarela (`FEE_DRIFT`)

#### 1. Especificación Técnica
- **Celdas del DAG:** Celdas 11 y 12 (`fee_module`).
- **Lógica de Ingeniería:**
  - Calcula el porcentaje real de comisión cobrada por cada transacción: `fee_pct = ABS(provider_fee) / ABS(provider_gross) * 100`.
  - Superpone tres capas en Altair (`hist + threshold_rule + threshold_label`): el histograma de frecuencias por proveedor, la línea vertical roja punteada en `x = 5.0%` (tope máximo contractual) y el conteo automático de violaciones (`fee_pct > 5.0`).

#### 2. Captura Visual del Bloque (`http://localhost:2718/`)
![Bloque 5 — Módulo 2: Histograma de Comisiones vs Umbral del 5%](assets/rca-blocks/block-05-fee-drift-module.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** Por contrato, ninguna pasarela debería cobrarnos más del **5.0% de comisión** (la línea vertical roja punteada). En el gráfico vemos que la gran mayoría de las operaciones están a la izquierda de la línea roja (Wise cobrando ~0.7% en color cian y PayPal cobrando ~3.4% en color violeta, que es lo normal). Sin embargo, a la derecha de la línea roja aparece un segundo grupo de barras entre el **6.5% y el 8.0%**: son exactamente **119 transacciones donde la pasarela nos cobró de más** (*Fee Drift*). Este bloque le entrega al equipo de FinOps la prueba estadística lista para reclamar la devolución de esas comisiones.

---

### Bloque 6: Módulo 3 — Cuello de Botella Operativo (`SETTLEMENT_LAG`)

#### 1. Especificación Técnica
- **Celdas del DAG:** Celdas 13 y 14 (`lag_module`).
- **Lógica de Ingeniería:**
  - Extrae el día de la semana del timestamp de liquidación (`dt.weekday()`) y etiqueta cada movimiento como **Día Hábil** (lunes a viernes, color cian) o **Fin de Semana** (sábado y domingo, color naranja).
  - Grafica la distribución de `lag_hours` con una regla vertical en el **SLA máximo de 72 horas** y calcula la mediana de demora junto con el volumen retenido en días no hábiles.

#### 2. Captura Visual del Bloque (`http://localhost:2718/`)
![Bloque 6 — Módulo 3: Distribución de Horas de Retraso y Efecto Fin de Semana](assets/rca-blocks/block-06-settlement-lag-module.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** No todas las diferencias son pérdidas de dinero; muchas veces el dinero simplemente "viene lento en el camino". En este gráfico vemos cuánto tardan en acreditarse los fondos: la torre alta de la izquierda son los pagos normales que se acreditan en **menos de 45 minutos (mediana de `0.4 horas`)**. Pero toda la cola extendida hacia la derecha (entre **24 y 72 horas**) son pagos demorados, y las barras naranjas nos revelan que **401 operaciones cayeron en fin de semana o feriado bancario**. Esto evita que Contabilidad dé por perdido un dinero que en realidad solo está retenido por el corte horario bancario (*cut-off*).

---

### Bloque 7: Módulo 4 — Diagnóstico de Pérdida de Eventos (`ORPHAN_LEDGER` / `ORPHAN_PROVIDER`)

#### 1. Especificación Técnica
- **Celdas del DAG:** Celdas 15 y 16 (`orphan_module`).
- **Lógica de Ingeniería:**
  - Aísla los registros donde falla el cruce bidireccional (`FULL OUTER JOIN`): `ORPHAN_LEDGER` (existe en nuestro libro contable pero no en el banco) y `ORPHAN_PROVIDER` (aparece cobrado en la pasarela pero no en nuestro sistema).
  - Combina en un layout horizontal `mo.hstack` (proporción 3:1) una serie temporal diaria por fecha de evento y un gráfico de anillo (*donut chart*) con la proporción de incidencias por proveedor.

#### 2. Captura Visual del Bloque (`http://localhost:2718/`)
![Bloque 7 — Módulo 4: Serie Temporal y Anillo de Eventos Huérfanos](assets/rca-blocks/block-07-orphan-diagnostics-module.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** Este es el bloque más crítico para Ingeniería de Plataforma y Auditoría. Las barras naranjas (**`ORPHAN_LEDGER`**) son ventas que nuestro sistema registró como exitosas pero cuyo dinero no figura en el extracto de PayPal o Wise; las barras rojas (**`ORPHAN_PROVIDER`**) son cobros que hizo la pasarela pero que nuestro sistema nunca enteró (generalmente porque se cayó un *webhook* o falló un mensaje en la cola). Verlos agrupados por día en el calendario permite detectar de inmediato si hubo un corte de servicio un día específico, mientras que el anillo de la derecha muestra si el problema viene más de PayPal o de Wise.

---

### Bloque 8: Tabla Dinámica de Auditoría Multi-Selección y Exportador CSV para Compliance

#### 1. Especificación Técnica
- **Celdas del DAG:** Celdas 17 a 20 (`table_view`, `export_section`).
- **Lógica de Ingeniería:**
  - Filtra todas las transacciones anómalas (`audit_status != 'EXACT_MATCH'`) dentro de la selección activa y las proyecta en un componente interactivo `mo.ui.table` con paginación de 15 registros por vista y casillas de selección múltiple (`selection="multi"`).
  - La Celda 19 serializa en memoria el subconjunto filtrado a bytes UTF-8 (`anomalies_for_export.write_csv().encode("utf-8")`) y construye el botón reactivo `mo.download` (`rca_anomalies_export.csv`).

#### 2. Captura Visual del Bloque (`http://localhost:2718/`)
![Bloque 8 — Tabla Interactiva de Anomalías y Botón de Descarga CSV](assets/rca-blocks/block-08-table-and-csv-export.png)

#### 3. ¿Qué estamos viendo aquí? (Lectura Operativa y de Negocio)
> 💡 **Traducido a lenguaje de negocio:** Después de entender el problema en los gráficos anteriores, el auditor necesita los nombres y apellidos de cada operación afectada (el número de referencia `TX-...`, el monto exacto y el motivo del fallo) para enviarlos al banco o cargarlos como evidencia contable. En este último bloque vemos la tabla detallada donde el analista puede marcar con un tilde (`☑`) las operaciones que está investigando y hacer clic en el botón azul **`⬇️ Descargar anomalías filtradas (.csv)`** para obtener al instante la planilla limpia de evidencias sin escribir una sola línea de código.

---

## 3. Flujo Operativo Recomendado en 5 Pasos

1. **Abrir el entorno interactivo (`http://localhost:2718/`):** Ejecutar `uv run marimo edit projects/proj-01-reconciliation/notebooks/reconciliation_rca.py`.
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
