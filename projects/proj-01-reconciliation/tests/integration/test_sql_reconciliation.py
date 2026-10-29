"""Integration tests for DuckDB analytical SQL engine, Queries, and Ground Truth accuracy."""

from pathlib import Path

import polars as pl
import pytest
from reconciliation.application.commands import RunReconciliationCommand
from reconciliation.application.queries import (
    GetRCAAnalyticsQuery,
    GetReconciliationSummaryQuery,
    GetTopVariancesByCurrencyQuery,
)
from reconciliation.interfaces.cli.container import build_container


@pytest.mark.integration
def test_reconciliation_output_schema():
    """Valida que DuckDB ejecute el FULL OUTER JOIN y proyecte todas las columnas de contrato."""
    project_root = Path(__file__).resolve().parents[2]
    container = build_container()
    df = container.run_reconciliation_handler.handle(
        RunReconciliationCommand(base_dir=project_root)
    )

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
def test_ground_truth_accuracy_and_application_queries():
    """Valida 100% de coincidencia contra Ground Truth y ejecución de Application Query Handlers."""
    project_root = Path(__file__).resolve().parents[2]
    container = build_container()
    df = container.run_reconciliation_handler.handle(
        RunReconciliationCommand(base_dir=project_root)
    )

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

    # Verificar Query Handlers de la capa Application
    parquet_path = project_root / "data/processed/reconciled_movements.parquet"
    summary_rows = container.summary_query_handler.handle(
        GetReconciliationSummaryQuery(parquet_path=parquet_path)
    )
    assert len(summary_rows) >= 5

    ranking_rows = container.ranking_query_handler.handle(
        GetTopVariancesByCurrencyQuery(parquet_path=parquet_path, top_n=2, limit=8)
    )
    assert len(ranking_rows) == 8
    assert all(int(r["variance_rank_in_currency"]) <= 2 for r in ranking_rows)

    rca_df = container.rca_query_handler.handle(
        GetRCAAnalyticsQuery(
            parquet_path=parquet_path,
            provider="PAYPAL",
            statuses=["FX_SLIPPAGE", "FEE_DRIFT"],
            min_abs_variance_usd=1.0,
        )
    )
    assert rca_df.height > 0
    assert set(rca_df["provider"].unique().to_list()) == {"PAYPAL"}
