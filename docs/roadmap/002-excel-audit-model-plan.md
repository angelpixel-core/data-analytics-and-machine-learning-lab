# 002 - Modelo de Auditoría y Automatización en Excel (Fase 1 / Proyecto 01)

---

## 1. Visión y Objetivos

El objetivo de este plan es materializar y automatizar el modelo de auditoría en Excel avanzado contemplado en la **Fase 1 (Excel & Exploración de Negocio)** y en el **Proyecto 01 (Conciliación Financiera)** del laboratorio:
1. **Consumo de datos crudos:** Cargar los extractos sintéticos generados en `projects/proj-01-reconciliation/data/raw/` (`core_ledger`, `paypal_statement`, `wise_statement`).
2. **Conversión contable:** Transformar los céntimos enteros (*Minor Currency Units*) a importes monetarios decimales formateados (`$#,##0.00`).
3. **Libro interactivo multi-hoja (`Fintech_Reconciliation_Audit_Model.xlsx`):**
   - **`Executive Summary`:** Tarjetas KPI dinámicas y matriz de desglose por estado de conciliación con fórmulas vivas (`COUNTA`, `COUNTIF`, `SUMIF`, `SUM`).
   - **`Ledger Reconciliation`:** Grilla operativa con cruce de referencias, fórmulas de varianza y estado anidado (`IF`), formato condicional semafórico y acciones recomendadas.

---

## 2. Especificación del Modelo

### 2.1 Pestaña 1: `Executive Summary`
- **Encabezado:** `Fintech Multi-Source Reconciliation & Audit Model` (Calibri 16pt bold `#1F4E79`). Subtítulo: `Automated cross-check: Core Ledger vs. PayPal & Wise Settlements`.
- **Tarjetas KPI (Fila 4-5, Columnas B a F):**
  - *Total Core Ledger Records:* `=COUNTA('Ledger Reconciliation'!A4:A{N})`
  - *Matched Records:* `=COUNTIF('Ledger Reconciliation'!L4:L{N}, "EXACT_MATCH")`
  - *Discrepancy / Orphan Count:* `=B5-C5`
  - *Total Ledger Gross Volume:* `=SUM('Ledger Reconciliation'!E4:E{N})`
  - *Net Reconciliation Variance:* `=SUM('Ledger Reconciliation'!K4:K{N})` (Fondo azul `#D9E1F2`).
- **Matriz por Estado (Filas 8-15):**
  - Estados: `EXACT_MATCH`, `SETTLEMENT_LAG`, `FEE_DRIFT`, `FX_SLIPPAGE`, `ORPHAN_LEDGER`.
  - Fórmulas de recuento (`COUNTIF`), peso porcentual (`% of Total`), monto total (`SUMIF`) y varianza neta (`SUMIF`).
  - Fila total con bordes contables (borde superior simple, borde inferior doble).

### 2.2 Pestaña 2: `Ledger Reconciliation`
- **Columnas A a M:** `Ledger Entry ID`, `TX Reference`, `Timestamp`, `Provider`, `Ledger Amount`, `Currency`, `Provider TX ID`, `Provider Gross`, `Provider Fee`, `Provider Net`, `Variance`, `Audit Status`, `Action Required`.
- **Fórmulas:**
  - `Provider Net`: `=IF(G{row}="NOT_FOUND", 0, H{row}+I{row})`
  - `Variance`: `=IF(G{row}="NOT_FOUND", E{row}, E{row}-H{row})`
  - `Audit Status`:
    ```excel
    =IF(G{row}="NOT_FOUND", "ORPHAN_LEDGER", IF(ABS(K{row})>1.0, "FX_SLIPPAGE", IF(ABS(I{row})>(ABS(E{row})*0.05), "FEE_DRIFT", IF(ABS(K{row})>0.01, "SETTLEMENT_LAG", "EXACT_MATCH"))))
    ```
  - `Action Required`: Recomendación operativa según el estado detectado.
- **Formato Condicional:** Reglas automáticas en verde suave (`EXACT_MATCH`), rojo suave (`ORPHAN_LEDGER`), y ámbar (`FEE_DRIFT` y `FX_SLIPPAGE`).

---

## 3. Entregables y Pruebas

- Script de generación: [`projects/proj-01-reconciliation/src/generate_excel_audit.py`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/src/generate_excel_audit.py)
- Archivo generado: `projects/proj-01-reconciliation/deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx`
- Suite de pruebas unitarias: `projects/proj-01-reconciliation/tests/test_excel_audit.py`
