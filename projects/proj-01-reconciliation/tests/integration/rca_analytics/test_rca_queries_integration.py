"""Integration tests for RCA Analytics Query Handler with DuckDB backend."""

from __future__ import annotations

from pathlib import Path

import polars as pl
import pytest
from reconciliation.interfaces.cli.container import build_container
from reconciliation.rca_analytics import GetRCAAnalyticsQuery


@pytest.mark.integration
@pytest.mark.reconciliation
def test_rca_query_filtering_and_aggregations() -> None:
    """Valida la ejecución de consultas analíticas forenses de RCA sobre DuckDB y Parquet."""
    proj_root = Path(__file__).resolve().parents[3]
    parquet_path = proj_root / "data" / "processed" / "reconciled_movements.parquet"

    if not parquet_path.exists():
        pytest.skip("reconciled_movements.parquet no existe aún; requiere ejecución previa.")

    container = build_container()

    # 1. Consulta sin filtros restrictivos (todos los movimientos)
    query_all = GetRCAAnalyticsQuery(parquet_path=parquet_path)
    df_all = container.rca_query_handler.handle(query_all)
    assert isinstance(df_all, pl.DataFrame)
    assert df_all.height == 1500

    expected_cols = {
        "transaction_reference",
        "provider",
        "currency",
        "ledger_amount",
        "provider_gross",
        "provider_fee",
        "gross_variance",
        "lag_hours",
        "audit_status",
    }
    assert expected_cols.issubset(set(df_all.columns))

    # 2. Filtrado forense por proveedor específico y anomalías de tarifa / slippage
    query_filtered = GetRCAAnalyticsQuery(
        parquet_path=parquet_path,
        provider="PAYPAL",
        statuses=["FX_SLIPPAGE", "FEE_DRIFT"],
        min_abs_variance_usd=1.0,
    )
    df_filtered = container.rca_query_handler.handle(query_filtered)
    assert isinstance(df_filtered, pl.DataFrame)
    assert df_filtered.height > 0
    assert set(df_filtered["provider"].unique().to_list()) == {"PAYPAL"}
    assert set(df_filtered["audit_status"].unique().to_list()).issubset(
        {"FX_SLIPPAGE", "FEE_DRIFT"}
    )
    assert df_filtered["gross_variance"].abs().min() >= 1.0
