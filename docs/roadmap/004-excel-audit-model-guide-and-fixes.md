# 004 - Corrección de Signos, Formato Condicional y Guía Documental del Modelo de Auditoría en Excel (Proyecto 01)

---

## 1. Visión y Diagnóstico Técnico

Este plan documenta el diagnóstico contable, la resolución del desbalance en transacciones de Wise, la incorporación de formato condicional semafórico para valores negativos y la publicación de la documentación formal de la interfaz Excel para el **Proyecto 01 (Conciliación Financiera Multi-Fuente)**:

### 1.1 Inconsistencia de Signos en Proveedores (Wise vs Core Ledger)
- **Problema:** En el generador sintético (`shared/generators/reconciliation_generator.py`), PayPal emite `gross_amount_cents` con signo contable (`+` para `INFLOW`, `-` para `OUTFLOW`), mientras que Wise emite `source_amount_cents` como una magnitud positiva absoluta (sin signo).
- **Impacto:** En el modelo de Excel, la columna de Varianza (Columna K) calculaba `E - H` (Monto Ledger - Bruto Proveedor). Para egresos de Wise:
  $$\text{Ledger} = -\$2,494.74 \quad \text{vs} \quad \text{Wise Gross} = +\$2,494.74 \implies (-\$2,494.74) - (+\$2,494.74) = -\$4,989.48$$
  Esto provocaba que la fórmula anidada `IF(ABS(K) > 1.0, "FX_SLIPPAGE")` clasificara erróneamente todas las operaciones de egreso de Wise como deslizamiento cambiario, acumulando una varianza artificial de **`($92,886.85)`** y elevando `FX_SLIPPAGE` de 5 casos reales a 30.

### 1.2 Convención Contable de Signos (GAAP / IFRS)
- En formato monetario contable `$#,##0.00;($#,##0.00);"-"`, los valores entre paréntesis `($...)` representan saldos negativos (egresos de fondos o deducciones).
- La tarjeta KPI E5 (`=SUM(E4:E103)`) calcula la suma algebraica de flujos. Denominarla "Total Ledger Gross Volume" generaba confusión cuando el saldo era negativo `($15,983.25)`. Se reclasifica como **"Net Ledger Cash Movement"** (Flujo Neto de Caja).

### 1.3 Formato Condicional Ergonómico y No Invasivo
- Se añade formato condicional automático para valores monetarios negativos (fondo rosa suave `#FCE8E6` y tipografía carmesí `#C00000`).
- Se mantienen los valores positivos en fondo neutro/limpio para evitar la sobrecarga visual de un semáforo invasivo en cada celda.

---

## 2. Tareas Ejecutadas (Checklist de Implementación)

### 2.1 Motor de Generación Excel (`generate_excel_audit.py`)
- [x] **Alineación de signos de Wise:** Asignar signo negativo a `source_amount_cents` cuando la transacción en el ledger corresponde a un egreso (`OUTFLOW` / `amount_cents < 0`).
- [x] **Clarificación de Tarjeta KPI E4/E5:** Renombrar el encabezado a `"Net Ledger Cash Movement"` manteniendo la fórmula dinámica `=SUM('Ledger Reconciliation'!E4:E103)`.
- [x] **Formato Condicional para Negativos en Resumen Ejecutivo:** Regla `CellIsRule(operator="lessThan", formula=["0"])` con fondo `#FCE8E6` y fuente `#C00000` sobre `E5:F5` y la tabla `E10:F15`.
- [x] **Formato Condicional para Negativos en Conciliación:** Aplicación de la regla sobre las columnas monetarias `E` (Ledger Amount), `H` (Provider Gross), `I` (Provider Fee), `J` (Provider Net) y `K` (Variance).
- [x] **Limpieza de advertencias de linter:** Cumplimiento estricto con longitud de línea $\le 100$ caracteres según `ruff`.

### 2.2 Suite de Pruebas Automatizadas (`tests/test_excel_audit.py`)
- [x] **Validación de título KPI:** Aserción `assert ws_summary["E4"].value == "Net Ledger Cash Movement"`.
- [x] **Validación de reglas condicionales:** Aserciones sobre la cantidad de reglas de formato condicional en ambas pestañas (`ws_summary` y `ws_recon`).
- [x] **Ejecución de test suites:** Validación de que los 8 tests del repositorio (`pytest`) pasan al 100%.

### 2.3 Documentación de la Interfaz y Gobernanza
- [x] **Publicación de la Guía de Interfaz:** Creación de `projects/proj-01-reconciliation/docs/002-excel-audit-guide.md` con diccionario exhaustivo de columnas (A a M), explicación de convenciones contables y matriz de resolución de anomalías.
- [x] **Actualización de Documentación Raíz del Proyecto:** Enlaces actualizados en `projects/proj-01-reconciliation/README.md` y `projects/proj-01-reconciliation/docs/001-walkthrough.md`.
- [x] **Índice Centralizado de Documentación:** Creación de `projects/proj-01-reconciliation/docs/README.md` para ordenar la lectura del proyecto.
- [x] **Sincronización de Árbol de Archivos:** Actualización de `TREE.txt` y persistencia en roadmap central `docs/roadmap/004-excel-audit-model-guide-and-fixes.md`.

---

## 3. Entregables y Artefactos

1. Generador de Excel: [`projects/proj-01-reconciliation/src/generate_excel_audit.py`](../../projects/proj-01-reconciliation/src/generate_excel_audit.py)
2. Libro Interactivo: [`projects/proj-01-reconciliation/deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx`](../../projects/proj-01-reconciliation/deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx)
3. Guía de Interfaz Excel: [`projects/proj-01-reconciliation/docs/002-excel-audit-guide.md`](../../projects/proj-01-reconciliation/docs/002-excel-audit-guide.md)
4. Guía de Ejecución (Walkthrough): [`projects/proj-01-reconciliation/docs/001-walkthrough.md`](../../projects/proj-01-reconciliation/docs/001-walkthrough.md)
5. Test Suite: [`projects/proj-01-reconciliation/tests/test_excel_audit.py`](../../projects/proj-01-reconciliation/tests/test_excel_audit.py)
