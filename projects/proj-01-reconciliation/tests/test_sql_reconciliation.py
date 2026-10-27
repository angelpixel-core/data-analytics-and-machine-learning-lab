"""Pruebas de integración para el motor analítico de conciliación en SQL con DuckDB."""

from pathlib import Path

import polars as pl
import pytest
from run_sql_reconciliation import run_reconciliation


@pytest.mark.integration
def test_reconciliation_output_schema():
    project_root = Path("projects/proj-01-reconciliation")
    df = run_reconciliation(project_root)

    expected_cols = {
        "transaction_reference",
        "ledger_entry_id",
        "provider_tx_id",
        "provider",
        "currency",
        "ledger_amount_cents",
        "ledger_amount",
        "provider_gross_cents",
        "provider_gross",
        "provider_fee_cents",
        "provider_fee",
        "provider_net_cents",
        "provider_net",
        "gross_variance_cents",
        "gross_variance",
        "lag_hours",
        "audit_status",
        "running_variance_by_currency_cents",
        "running_variance_by_currency",
        "cumulative_anomalies_by_provider",
        "variance_rank_in_currency",
    }
    assert expected_cols.issubset(set(df.columns))
    assert df.height > 0
    assert "EXACT_MATCH" in df["audit_status"].unique().to_list()


@pytest.mark.integration
def test_ground_truth_accuracy():
    project_root = Path("projects/proj-01-reconciliation")
    df = run_reconciliation(project_root)

    gt_path = project_root / "data/raw/reconciliation_ground_truth.parquet"
    assert gt_path.exists()

    gt = pl.read_parquet(gt_path)
    comparison = df.join(
        gt.select(["transaction_reference", "anomaly_type"]),
        on="transaction_reference",
        how="inner",
    )

    matches = comparison.filter(pl.col("audit_status") == pl.col("anomaly_type")).height
    total = comparison.height

    # Exactitud perfecta (100%) entre el motor determinista y el SQL
    assert total > 0
    assert matches == total
