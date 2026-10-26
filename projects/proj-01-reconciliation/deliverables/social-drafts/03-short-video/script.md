# Guión para Video Corto (TikTok / Instagram Reels / YouTube Shorts)

**Formato:** Video vertical 9:16 (1080 x 1920 px)  
**Duración Objetivo:** 50 - 55 segundos  
**Tono:** Dinámico, directo, de ingeniero a desarrollador.

---

## Estructura de Grabación y Teleprompter

### [00:00 - 00:06] Gancho Visual y Retención
*   **En pantalla:** Split-screen vertical. Arriba: pantalla de Excel con celdas rojas de error `#N/A`. Abajo: terminal con DuckDB procesando 1,500 filas en 0.03 segundos.
*   **Audio (SFX):** Sonido de error de Windows seguido de un *whoosh* rápido.
*   **Voz en off / Cámara:**  
    > *"Si creías que el trabajo de backend terminaba cuando guardabas la transacción en Postgres con un `COMMIT`... te tengo malas noticias."*

---

### [00:06 - 00:22] El Problema en Producción
*   **En pantalla:** Hablando a cámara con zoom sutil. Aparecen tarjetas animadas a los lados con las 3 fricciones.
*   **Voz en off / Cámara:**  
    > *"En cualquier app financiera que use pasarelas como PayPal o Wise, los extractos bancarios NUNCA coinciden exactos con tu base de datos.*  
    > *¿Por qué?*  
    > *Primero: **Settlement lag**; la plata impacta dos días después.*  
    > *Segundo: **FX Slippage**; el dólar varió antes de que liquidaran.*  
    > *Y tercero: **Comisiones imprevistas** que tu API no calculó."*

---

### [00:22 - 00:40] La Solución de Ingeniería (OLAP con DuckDB)
*   **En pantalla:** Screen recording del código en VS Code haciendo zoom al `FULL OUTER JOIN` y a la Window Function `SUM(gross_variance_cents) OVER (...)`.
*   **Audio (SFX):** Sonido de tecleo sutil y *ping* de éxito.
*   **Voz en off / Cámara:**  
    > *"En vez de pasar horas arreglando Excels colgados, armé un motor analítico con DuckDB leyendo directo sobre archivos Parquet.*  
    > *Guardamos todo en céntimos enteros para no perder precisión decimal.*  
    > *Y con una sola Window Function acumulada, calculas el desvío exacto por divisa en menos de un segundo y detectas movimientos huérfanos al instante."*

---

### [00:40 - 00:52] Resultados y Llamado a la Acción (CTA)
*   **En pantalla:** Cámara frontal mostrando en segundo plano el dashboard de Excel interactivo con las tarjetas KPI en verde y el test de `pytest` pasando con 100% de coincidencia.
*   **Voz en off / Cámara:**  
    > *"Validamos 1,500 transacciones con 100% de precisión contra un Ground Truth automatizado.*  
    > *Subí la arquitectura completa, los datasets sintéticos y el modelo descargable a mi repositorio.*  
    > *Link en mi perfil para ver el proyecto completo."*

---

## Checklist de Edición y Subtítulos
- [ ] Subtítulos dinámicos palabra por palabra (estilo CapCut / Alex Hormozi) con palabras clave en amarillo y verde neón (`Postgres`, `PayPal`, `DuckDB`, `Window Functions`, `100%`).
- [ ] Música de fondo: Lo-fi beat o Tech-house sutil con volumen al 12%.
- [ ] Gancho visual en los primeros 3 segundos asegurado.
