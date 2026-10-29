-- Motor Analítico de Conciliación Multi-Fuente (DuckDB)
-- Normaliza extractos de PayPal y Wise con el Core Ledger,
-- preserva aritmética en céntimos enteros (Minor Currency Units)
-- y calcula métricas de auditoría y dispersión con Window Functions.

WITH normalized_paypal AS (
    SELECT
        reference_id AS tx_ref,
        transaction_id AS provider_tx_id,
        'PAYPAL' AS provider,
        CAST(date AS TIMESTAMP) AS provider_timestamp,
        currency,
        CAST(gross_amount_cents AS BIGINT) AS provider_gross_cents,
        CAST(fee_amount_cents AS BIGINT) AS provider_fee_cents,
        CAST(net_amount_cents AS BIGINT) AS provider_net_cents,
        1.0 AS fx_applied_rate
    FROM read_parquet('projects/proj-01-reconciliation/data/raw/paypal_statement.parquet')
),

normalized_wise AS (
    SELECT
        merchant_reference AS tx_ref,
        transfer_id AS provider_tx_id,
        'WISE' AS provider,
        CAST(created_on AS TIMESTAMP) AS provider_timestamp,
        source_currency AS currency,
        CAST(source_amount_cents AS BIGINT) AS provider_gross_cents,
        -CAST(fee_cents AS BIGINT) AS provider_fee_cents,
        CAST(source_amount_cents - fee_cents AS BIGINT) AS provider_net_cents,
        CAST(exchange_rate AS DOUBLE) AS fx_applied_rate
    FROM read_parquet('projects/proj-01-reconciliation/data/raw/wise_statement.parquet')
),

all_providers AS (
    SELECT * FROM normalized_paypal
    UNION ALL
    SELECT * FROM normalized_wise
),

raw_ledger AS (
    SELECT
        entry_id AS ledger_entry_id,
        transaction_reference AS tx_ref,
        account_id,
        provider,
        CAST(created_at AS TIMESTAMP) AS ledger_timestamp,
        currency,
        direction,
        CAST(amount_cents AS BIGINT) AS ledger_amount_cents
    FROM read_parquet('projects/proj-01-reconciliation/data/raw/core_ledger.parquet')
),

matched_movements AS (
    SELECT
        COALESCE(l.tx_ref, p.tx_ref) AS transaction_reference,
        l.ledger_entry_id,
        l.account_id,
        COALESCE(l.provider, p.provider) AS provider,
        l.ledger_timestamp,
        p.provider_timestamp,
        COALESCE(l.currency, p.currency) AS currency,
        l.ledger_amount_cents,
        p.provider_tx_id,
        p.provider_gross_cents,
        p.provider_fee_cents,
        p.provider_net_cents,
        p.fx_applied_rate,
        -- Varianza en céntimos y latencia temporal en segundos
        COALESCE(ABS(l.ledger_amount_cents), 0) - COALESCE(ABS(p.provider_gross_cents), 0) AS gross_variance_cents,
        EPOCH(p.provider_timestamp) - EPOCH(l.ledger_timestamp) AS lag_seconds
    FROM raw_ledger l
    FULL OUTER JOIN all_providers p ON l.tx_ref = p.tx_ref
),

classified_audit AS (
    SELECT
        *,
        CASE
            WHEN ledger_entry_id IS NULL THEN 'ORPHAN_PROVIDER'
            WHEN provider_tx_id IS NULL THEN 'ORPHAN_LEDGER'
            WHEN ABS(gross_variance_cents) > 100 THEN 'FX_SLIPPAGE'
            WHEN ABS(provider_fee_cents) > (ABS(ledger_amount_cents) * 0.05) THEN 'FEE_DRIFT'
            WHEN lag_seconds > 86400 THEN 'SETTLEMENT_LAG'
            ELSE 'EXACT_MATCH'
        END AS audit_status
    FROM matched_movements
),

windowed_metrics AS (
    SELECT
        transaction_reference,
        ledger_entry_id,
        provider_tx_id,
        provider,
        currency,
        ledger_timestamp,
        provider_timestamp,
        ledger_amount_cents,
        ROUND(ledger_amount_cents / 100.0, 2) AS ledger_amount,
        provider_gross_cents,
        ROUND(provider_gross_cents / 100.0, 2) AS provider_gross,
        provider_fee_cents,
        ROUND(provider_fee_cents / 100.0, 2) AS provider_fee,
        provider_net_cents,
        ROUND(provider_net_cents / 100.0, 2) AS provider_net,
        gross_variance_cents,
        ROUND(gross_variance_cents / 100.0, 2) AS gross_variance,
        ROUND(lag_seconds / 3600.0, 2) AS lag_hours,
        audit_status,
        -- Window Function 1: Varianza acumulada histórica por divisa (en céntimos y decimal)
        SUM(gross_variance_cents) OVER (
            PARTITION BY currency
            ORDER BY COALESCE(ledger_timestamp, provider_timestamp)
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS running_variance_by_currency_cents,
        ROUND(
            SUM(gross_variance_cents) OVER (
                PARTITION BY currency
                ORDER BY COALESCE(ledger_timestamp, provider_timestamp)
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
            ) / 100.0,
            2
        ) AS running_variance_by_currency,
        -- Window Function 2: Conteo acumulado de incidencias por proveedor
        SUM(
            CASE
                WHEN audit_status != 'EXACT_MATCH' THEN 1
                ELSE 0
            END
        ) OVER (
            PARTITION BY provider
            ORDER BY COALESCE(ledger_timestamp, provider_timestamp)
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_anomalies_by_provider,
        -- Window Function 3: Ranking de discrepancias absolutas dentro de cada divisa
        DENSE_RANK() OVER (
            PARTITION BY currency
            ORDER BY ABS(gross_variance_cents) DESC
        ) AS variance_rank_in_currency
    FROM classified_audit
)

SELECT *
FROM windowed_metrics
ORDER BY COALESCE(ledger_timestamp, provider_timestamp) ASC;

