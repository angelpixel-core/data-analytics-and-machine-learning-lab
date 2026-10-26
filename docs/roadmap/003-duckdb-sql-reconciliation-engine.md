# 003 - Motor de Conciliación en SQL Analítico con DuckDB (Fase 2 / Proyecto 01)

---

## 1. Visión y Objetivos

El objetivo de este plan es diseñar, normalizar y validar el **Motor de Conciliación en SQL Analítico** correspondiente a la **Fase 2 (SQL Analítico & OLAP Thinking)** y al **Proyecto 01 (Conciliación Financiera)** del laboratorio:
1. **Normalización Multi-Proveedor con CTEs:** Unificar los esquemas dispares de PayPal y Wise con el Core Ledger bajo un contrato de datos homogéneo en DuckDB.
2. **Aritmética en Céntimos Enteros:** Preservar la exactitud contable realizando todas las uniones, diferencias de varianza y cálculos acumulados sobre enteros (`_cents`), proyectando además su conversión decimal (`/ 100.0`).
3. **Window Functions Avanzadas:** Implementar métricas analíticas de agregación temporal (`SUM() OVER`) y ranking analítico (`DENSE_RANK() OVER`) para análisis de dispersión por divisa y proveedor.
4. **Taxonomía Unificada de Auditoría:** Estandarizar la clasificación en 6 estados exactos (`EXACT_MATCH`, `SETTLEMENT_LAG`, `FEE_DRIFT`, `FX_SLIPPAGE`, `ORPHAN_LEDGER`, `ORPHAN_PROVIDER`).
5. **Runner y Validación Automática:** Script en Python que procesa los datos en memoria con DuckDB, exporta el dataset a `data/processed/reconciled_movements.parquet` y valida automáticamente la exactitud contra el Ground Truth en la suite de pruebas `pytest`.

---

## 2. Arquitectura de Consultas (DuckDB)

### 2.1 Cadena de CTEs
- `normalized_paypal`: Proyecta `tx_ref`, `provider_tx_id`, `provider_gross_cents`, `provider_fee_cents`, `provider_net_cents` y fecha estandarizada.
- `normalized_wise`: Proyecta `merchant_reference` como `tx_ref`, `source_amount_cents` como bruto, comisiones deducidas y tasa FX aplicada.
- `all_providers`: `UNION ALL` de los proveedores normalizados.
- `raw_ledger`: Transacciones internas del Core Ledger.
- `matched_movements`: `FULL OUTER JOIN` por `tx_ref`, calculando la varianza bruta en céntimos y el desfasaje temporal en segundos (`lag_seconds`).
- `classified_audit`: Clasificación condicional determinista de las anomalías en los 6 estados.
- `windowed_metrics`:
  - `running_variance_by_currency_cents`: `SUM(gross_variance_cents) OVER (PARTITION BY currency ORDER BY ... ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`
  - `cumulative_anomalies_by_provider`: `SUM(CASE WHEN audit_status != 'EXACT_MATCH' THEN 1 ELSE 0 END) OVER (PARTITION BY provider ...)`
  - `variance_rank_in_currency`: `DENSE_RANK() OVER (PARTITION BY currency ORDER BY ABS(gross_variance_cents) DESC)`

---

## 3. Entregables y Pruebas

- Script SQL analítico: [`projects/proj-01-reconciliation/sql/reconcile_movements.sql`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/sql/reconcile_movements.sql)
- Runner automatizado: [`projects/proj-01-reconciliation/src/run_sql_reconciliation.py`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/src/run_sql_reconciliation.py)
- Dataset procesado: `projects/proj-01-reconciliation/data/processed/reconciled_movements.parquet`
- Suite de pruebas unitarias: [`projects/proj-01-reconciliation/tests/test_sql_reconciliation.py`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/tests/test_sql_reconciliation.py)
