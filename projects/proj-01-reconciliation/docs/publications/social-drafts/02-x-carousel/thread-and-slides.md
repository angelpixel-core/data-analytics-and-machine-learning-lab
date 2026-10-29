# Hilo de X (Twitter) & Guión para Carrusel de Instagram / LinkedIn

---

## Parte A: Hilo para X (Twitter) 🧵

### Post 1 / 6 (Hook)
¿Por qué tu base de datos dice que cobraste $1,000 USD pero tu cuenta bancaria dice $965 USD? 🤔

En backend asumimos que si hubo `COMMIT` en Postgres, el trabajo terminó.

Pero en Fintech la realidad es otra. Hablemos de conciliación multi-fuente y cómo resolverla con SQL moderno 👇 🧵

---

### Post 2 / 6 (El Problema)
En plataformas de pagos, las transacciones casi nunca coinciden 1 a 1:

1️⃣ Settlement Lag: Cobras hoy, la plata impacta 48h después.
2️⃣ Fee Drift: Comisiones no contempladas en el checkout.
3️⃣ FX Slippage: Variación cambiaria entre captura y liquidación.
4️⃣ Huérfanas: Webhooks que nunca llegaron.

---

### Post 3 / 6 (La Solución Tradicional y su Límite)
El reflejo estándar en operaciones es abrir Excel:
- Cruzar con `XLOOKUP` sobre el `transaction_id`.
- Formato condicional en rojo para desvíos > $1.00 USD.
- Tabla dinámica para el reporte semanal.

Funciona para 300 filas. Con 300,000 colapsa y no es testeable.

---

### Post 4 / 6 (Arquitectura OLAP con DuckDB)
¿La alternativa de ingeniería? Procesar en memoria con DuckDB sobre archivos Parquet:

1. Normalizar esquemas dispares (PayPal vs Wise) mediante CTEs.
2. Aritmética en céntimos enteros (`BIGINT`) para evitar errores de coma flotante.
3. `FULL OUTER JOIN` para detectar huérfanas en ambos sentidos.

---

### Post 5 / 6 (Snippet de Window Functions)
Para auditar el desvío acumulado en USD o EUR a lo largo del mes sin subconsultas lentas:

```sql
SUM(gross_variance_cents) OVER (
    PARTITION BY currency 
    ORDER BY event_timestamp
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
) AS running_variance_by_currency_cents
```

Mapeo cronológico instantáneo de dónde se están escapando los fondos.

---

### Post 6 / 6 (Resultados & CTA)
Resultado: 1,500 transacciones auditadas en 0.25s en memoria, con validación automatizada contra Ground Truth al 100% en pytest.

Repositorio con el generador sintético, modelo de Excel y queries completas:
🔗 [github.com/angelszymczak/data-analytics-and-machine-learning-lab]

¿Cómo resuelven la conciliación en su stack? RT si te sirvió 🔁

---

## Parte B: Diapositivas para Carrusel Gráfico (Instagram / LinkedIn)

### Slide 1: Portada
- **Texto Principal:** ¿Por qué tu Ledger dice $1,000 pero tu Banco dice $965?
- **Subtítulo:** Anatomía de un motor de conciliación financiera con DuckDB y SQL Analítico.
- **Visual:** Split visual entre un log de base de datos y un extracto bancario con discrepancia.

### Slide 2: Las 4 Fricciones Reales
- **Settlement Lag:** La orden se creó hoy, los fondos se liquidan en 48h.
- **Fee Drift:** El proveedor dedujo más comisión de la esperada.
- **FX Slippage:** El tipo de cambio fluctuó antes de la liquidación.
- **Orphan Records:** Webhooks caídos o cobros manuales sin registrar.

### Slide 3: Por Qué Excel se Queda Corto
- `XLOOKUP` y tablas dinámicas resuelven casos ad-hoc.
- Pero no escalan a millones de transacciones.
- Carecen de testing automatizado, versionado semántico y reproducibilidad.

### Slide 4: El Pipeline Engineering-First
- Datasets en **Parquet** (columnar y liviano).
- Precisión contable en **céntimos enteros** (`amount_cents`).
- Cruce integral con **`FULL OUTER JOIN`** para no perder transacciones de ningún lado.

### Slide 5: El Poder de las Window Functions
- **Running Totals:** Varianza acumulada histórica por divisa (`SUM() OVER`).
- **Priorización:** Ranking de anomalías críticas por divisa (`DENSE_RANK() OVER`).
- **Salida:** Todo en memoria en menos de 1 segundo con DuckDB.

### Slide 6: Resultados y Conclusión
- ✅ 100% de concordancia contra Ground Truth en la suite de `pytest`.
- ✅ Modelo descargable en Excel y código abierto disponible.
- **CTA:** Guarda este carrusel y revisa la arquitectura completa en el link de la bio.
