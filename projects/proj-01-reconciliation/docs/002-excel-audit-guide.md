# Guía del Modelo de Auditoría Financiera en Excel

Esta guía documenta la arquitectura, convención contable, fórmulas vivas y diccionario de datos del libro interactivo de auditoría:
[`deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx`](../deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx).

---

## 1. Convención Contable y Signos Financieros

El modelo utiliza el formato contable estándar internacional (**GAAP / IFRS**):

```text
$#,##0.00;($#,##0.00);"-"
```

### ¿Qué significan los paréntesis `($...)`?
En contabilidad corporativa y tesorería fintech, **los paréntesis indican valores negativos**. Se prefieren a los signos menos (`-`) porque evitan confusiones ópticas con guiones de separación y destacan inmediatamente deducciones, salidas de capital o pérdidas.

| Formato Visual | Significado Financiero | Interpretación en el Ledger |
| :--- | :--- | :--- |
| **`$1,456.94`** | **Positivo (Ingreso / Inflow)** | Dinero que ingresa a la plataforma por depósitos o cobros a usuarios. |
| **`($2,494.74)`** | **Negativo (Egreso / Outflow)** | Dinero que egresa de la plataforma por retiros, transferencias o pagos a comercios. |
| **`($18.66)`** | **Deducción (Fee)** | Comisión operativa descontada por la pasarela externa (costo operativo). |
| **`$ -`** | **Cero / Cuadrado** | Saldo en cero o conciliación exacta con varianza $0.00. |

### ¿Por qué el movimiento neto puede ser negativo `($15,983.25)`?
En la tarjeta KPI **Net Ledger Cash Movement** (`E5`), la fórmula suma algebraicamente todos los movimientos del ledger:

$$\text{Net Cash Movement} = \sum (\text{Inflows}) + \sum (\text{Outflows})$$

Si durante la ventana de auditoría los usuarios retiraron o transfirieron más fondos de los que depositaron (por ejemplo, $\$120,000$ en ingresos frente a $\$135,983.25$ en egresos), el balance neto de flujo de caja es **`($15,983.25)`**. Esto refleja fielmente la posición de liquidez neta del negocio.

### Estilo Visual No Invasivo
Para maximizar la ergonomía visual y evitar el efecto saturado de "árbol de navidad" o semáforo estridente:
- **Valores Negativos:** Celdas con fondo rosa pastel suave (`#FCE8E6`) y tipografía carmesí (`#C00000`). Permiten al auditor localizar al instante egresos y déficits.
- **Valores Positivos:** Celdas limpias con fondo blanco/neutro y tipografía oscura de alto contraste, manteniendo la sobriedad ejecutiva recomendada por las mejores prácticas bancarias.

---

## 2. Pestaña 1: "Executive Summary"

Diseñada para directores financieros (CFO) y líderes de auditoría externa. Contiene tarjetas KPI de alto nivel y una tabla de distribución por estado de auditoría.

```
+-----------------------------------------------------------------------------------------------------+
| Executive Summary                                                                                   |
|                                                                                                     |
| [ Total Records ]   [ Matched Records ]   [ Discrepancies ]   [ Net Cash Flow ]   [ Net Variance ]  |
|      B4 / B5               C4 / C5             D4 / D5             E4 / E5             F4 / F5      |
|                                                                                                     |
|  Audit Status Breakdown                                                                             |
|  +--------------------+--------------+------------+--------------------+--------------------+       |
|  | Status (B)         | Count (C)    | % Tot (D)  | Total Amount (E)   | Net Variance (F)   |       |
|  +--------------------+--------------+------------+--------------------+--------------------+       |
+-----------------------------------------------------------------------------------------------------+
```

### 2.1 Tarjetas KPI (Filas 4–5)

| Celda | Nombre de Métrica | Fórmula Viva de Excel | Descripción y Uso Ejecutivo |
| :---: | :--- | :--- | :--- |
| **B4:B5** | **Total Core Ledger Records** | `=COUNTA('Ledger Reconciliation'!A4:A103)` | Volumen total de asientos contables auditados en la muestra. |
| **C4:C5** | **Matched Records** | `=COUNTIF('Ledger Reconciliation'!L4:L103, "EXACT_MATCH")` | Cantidad de transacciones liquidadas con varianza cero y sin anomalías. |
| **D4:D5** | **Discrepancy / Orphan Count** | `=B5-C5` | Total de movimientos que requieren atención operativa o investigación. |
| **E4:E5** | **Net Ledger Cash Movement** | `=SUM('Ledger Reconciliation'!E4:E103)` | Flujo neto de efectivo del ledger (Ingresos menos Egresos). |
| **F4:F5** | **Net Reconciliation Variance** | `=SUM('Ledger Reconciliation'!K4:K103)` | Suma total del descuadre financiero entre el Ledger y las pasarelas. |

### 2.2 Tabla de Desglose: "Audit Status Breakdown" (Filas 8–15)

Agrupa y cuantifica el impacto financiero de cada estado de auditoría mediante fórmulas dinámicas `COUNTIF` y `SUMIF`.

| Fila | Categoría de Estado | Fórmula Conteo (Col C) | Fórmula % Total (Col D) | Fórmula Monto Ledger (Col E) | Fórmula Varianza Neta (Col F) |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **10** | `EXACT_MATCH` | `=COUNTIF('Ledger Reconciliation'!$L$4:$L$103, B10)` | `=C10/$C$15` | `=SUMIF('Ledger Reconciliation'!$L$4:$L$103, B10, 'Ledger Reconciliation'!$E$4:$E$103)` | `=SUMIF('Ledger Reconciliation'!$L$4:$L$103, B10, 'Ledger Reconciliation'!$K$4:$K$103)` |
| **11** | `SETTLEMENT_LAG` | `=COUNTIF('Ledger Reconciliation'!$L$4:$L$103, B11)` | `=C11/$C$15` | `=SUMIF('Ledger Reconciliation'!$L$4:$L$103, B11, 'Ledger Reconciliation'!$E$4:$E$103)` | `=SUMIF('Ledger Reconciliation'!$L$4:$L$103, B11, 'Ledger Reconciliation'!$K$4:$K$103)` |
| **12** | `FEE_DRIFT` | `=COUNTIF('Ledger Reconciliation'!$L$4:$L$103, B12)` | `=C12/$C$15` | `=SUMIF('Ledger Reconciliation'!$L$4:$L$103, B12, 'Ledger Reconciliation'!$E$4:$E$103)` | `=SUMIF('Ledger Reconciliation'!$L$4:$L$103, B12, 'Ledger Reconciliation'!$K$4:$K$103)` |
| **13** | `FX_SLIPPAGE` | `=COUNTIF('Ledger Reconciliation'!$L$4:$L$103, B13)` | `=C13/$C$15` | `=SUMIF('Ledger Reconciliation'!$L$4:$L$103, B13, 'Ledger Reconciliation'!$E$4:$E$103)` | `=SUMIF('Ledger Reconciliation'!$L$4:$L$103, B13, 'Ledger Reconciliation'!$K$4:$K$103)` |
| **14** | `ORPHAN_LEDGER` | `=COUNTIF('Ledger Reconciliation'!$L$4:$L$103, B14)` | `=C14/$C$15` | `=SUMIF('Ledger Reconciliation'!$L$4:$L$103, B14, 'Ledger Reconciliation'!$E$4:$E$103)` | `=SUMIF('Ledger Reconciliation'!$L$4:$L$103, B14, 'Ledger Reconciliation'!$K$4:$K$103)` |
| **15** | **Total** | `=SUM(C10:C14)` | `=SUM(D10:D14)` (100.0%) | `=SUM(E10:E14)` | `=SUM(F10:F14)` |

---

## 3. Pestaña 2: "Ledger Reconciliation"

Esta hoja presenta la reconciliación línea por línea entre el sistema interno y los extractos externos.

### 3.1 Diccionario de Columnas (A–M)

| Col | Encabezado | Tipo de Dato | Origen / Fórmula Viva | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| **A** | `Ledger Entry ID` | Alfanumérico | `core_ledger.parquet: entry_id` | Identificador único de asiento contable en la base de datos interna. |
| **B** | `TX Reference` | Alfanumérico | `core_ledger.parquet: transaction_reference` | Llave foránea de correlación (`TX-100...`) compartida con la pasarela. |
| **C** | `Timestamp` | Fecha / Hora | `core_ledger.parquet: created_at` | Momento exacto (UTC) de registro en el libro mayor. |
| **D** | `Provider` | Categórico | `PAYPAL` o `WISE` | Pasarela o procesador de pagos involucrado. |
| **E** | `Ledger Amount` | Moneda (`$`) | `amount_cents / 100.0` | Monto contable registrado. Positivo para ingreso, negativo `($...)` para egreso. |
| **F** | `Currency` | Categórico | `USD`, `EUR`, `GBP` | Moneda base de la transacción. |
| **G** | `Provider TX ID` | Alfanumérico | Extracto externo o `"NOT_FOUND"` | Identificador de liquidación del proveedor (ej. `PP-800...` o `WISE-900...`). |
| **H** | `Provider Gross` | Moneda (`$`) | Extracto con signo contable | Monto bruto liquidado por la pasarela con el signo correspondiente a la dirección. |
| **I** | `Provider Fee` | Moneda (`$`) | Extracto (`-$...`) | Comisión deducida por la pasarela. Siempre negativa o cero. |
| **J** | `Provider Net` | Moneda (`$`) | `=IF(G4="NOT_FOUND", 0, H4+I4)` | Monto neto liquidado en la cuenta bancaria de la empresa. |
| **K** | `Variance` | Moneda (`$`) | `=IF(G4="NOT_FOUND", E4, E4-H4)` | Descuadre contable: `Monto Ledger - Monto Bruto Proveedor`. |
| **L** | `Audit Status` | Categórico | Fórmula condicional anidada | Categorización semafórica de la transacción. |
| **M** | `Action Required` | Texto | `=IF(L4="EXACT_MATCH", ...)` | Instrucción operativa automática para el equipo de finanzas. |

### 3.2 Fórmulas Clave de Auditoría

#### Varianza (Columna K):
```excel
=IF(G4="NOT_FOUND", E4, E4-H4)
```
- Si la pasarela no tiene registro (`NOT_FOUND`), la varianza es **el monto total del ledger** ($E_i$).
- Si la pasarela existe, la varianza es la diferencia exacta entre lo que dice el libro mayor y lo que acreditó el proveedor ($E_i - H_i$). Si ambos coinciden (por ejemplo, $-\$2,494.74 - (-\$2,494.74) = \$0.00$), la varianza es **`$ -`** (cero).

#### Clasificación Multicondicional (Columna L):
```excel
=IF(G4="NOT_FOUND", "ORPHAN_LEDGER", 
 IF(ABS(K4)>1.0, "FX_SLIPPAGE", 
 IF(ABS(I4)>(ABS(E4)*0.05), "FEE_DRIFT", 
 IF(ABS(K4)>0.01, "SETTLEMENT_LAG", "EXACT_MATCH"))))
```

#### Acción Requerida (Columna M):
```excel
=IF(L4="EXACT_MATCH", "None - Settled", 
 IF(L4="ORPHAN_LEDGER", "Investigate missing webhook", 
 IF(L4="FEE_DRIFT", "Review gateway fee tier", 
 IF(L4="FX_SLIPPAGE", "Check FX conversion rate", "Monitor settlement delay"))))
```

---

## 4. Matriz de Anomalías y Playbook de Resolución

| Estado de Auditoría | Estilo Visual en Excel | Condición Disparadora | Causa Raíz Técnica | Playbook de Acción Operativa |
| :--- | :---: | :--- | :--- | :--- |
| **`EXACT_MATCH`** | Verde suave (`#E2EFDA`) | $\text{Varianza} = \$0.00$ y $\text{Fee} \le 5\%$ | Transacción liquidada con total exactitud. | Ninguna acción requerida. Conciliación automática cerrada. |
| **`ORPHAN_LEDGER`** | Salmón intenso (`#FCE4D6`) | `Provider TX ID = "NOT_FOUND"` | Webhook de pasarela perdido, fallo de red o caída de API externa. | Reenviar webhook desde el dashboard de PayPal/Wise o consultar API por `reference_id`. |
| **`FX_SLIPPAGE`** | Ámbar suave (`#FFF2CC`) | $\vert\text{Varianza}\vert > \$1.00$ | Desfase entre la tasa de cambio cotizada y la tasa efectiva al liquidar. | Ajustar spread de divisa contratado o imputar pérdida por deslizamiento cambiario. |
| **`FEE_DRIFT`** | Ámbar suave (`#FFF2CC`) | $\vert\text{Fee}\vert > 5\% \times \vert\text{Monto}\vert$ | Comisión cobrada superior al acuerdo comercial estándar. | Abrir ticket de disputa comercial con la pasarela para reclamar devolución de comisiones. |
| **`SETTLEMENT_LAG`** | Azul suave (`#EDF2F8`) | Latencia temporal $> 24$ horas | Transferencia transfronteriza retenida por revisión antifraude / fin de semana. | Monitorear cola de compensación bancaria (ACH / SEPA); no intervenir antes de 72h. |

---

## 5. Automatización y Regeneración del Modelo

El libro interactivo se genera de forma 100% determinística y automatizada mediante el adaptador `OpenPyXLAuditExporterAdapter` (`ExportExcelAuditCommand`) desde la terminal:

```bash
make stack/export/excel
# O invocando directamente el entrypoint CLI:
uv run python projects/proj-01-reconciliation/bin/export --format excel --sample-size 100
```

### Pruebas Automatizadas del Libro Excel:
El archivo y sus fórmulas se validan en el pipeline de CI (`.github/workflows/ci.yml`) con:

```bash
uv run pytest projects/proj-01-reconciliation/tests/test_excel_audit.py -v
```

---

## 6. Siguiente Paso Recomendado

Para una interpretación analítica exhaustiva de los resultados obtenidos en este modelo y su traducción directa a decisiones estratégicas de alta dirección, consulta el siguiente documento:

👉 **[003 - Preguntas de Negocio e Insights para el CFO](003-cfo-business-questions-and-insights.md):** Tasa de STP (61%), fuga en FX Slippage ($92.8K), impacto de webhooks caídos y playbook operativo con SLAs.

