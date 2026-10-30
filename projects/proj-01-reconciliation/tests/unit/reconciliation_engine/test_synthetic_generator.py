"""Pruebas unitarias para el generador sintético determinista de conciliación financiera."""

import polars as pl
import pytest
from reconciliation.reconciliation_engine.infrastructure.generators import (
    ReconciliationDataGenerator,
)


@pytest.mark.unit
def test_generator_determinism():
    gen1 = ReconciliationDataGenerator(seed=42)
    gen2 = ReconciliationDataGenerator(seed=42)

    df_ledger1, df_pp1, df_wise1, df_gt1 = gen1.generate(n_transactions=50)
    df_ledger2, df_pp2, df_wise2, df_gt2 = gen2.generate(n_transactions=50)

    assert df_ledger1.equals(df_ledger2)
    assert df_pp1.equals(df_pp2)
    assert df_wise1.equals(df_wise2)
    assert df_gt1.equals(df_gt2)


@pytest.mark.unit
def test_minor_currency_units_are_integers():
    gen = ReconciliationDataGenerator(seed=123)
    df_ledger, df_pp, df_wise, df_gt = gen.generate(n_transactions=100)

    # Core Ledger
    assert df_ledger["amount_cents"].dtype == pl.Int64

    # PayPal
    assert df_pp["gross_amount_cents"].dtype == pl.Int64
    assert df_pp["fee_amount_cents"].dtype == pl.Int64
    assert df_pp["net_amount_cents"].dtype == pl.Int64

    # Wise
    assert df_wise["source_amount_cents"].dtype == pl.Int64
    assert df_wise["target_amount_cents"].dtype == pl.Int64
    assert df_wise["fee_cents"].dtype == pl.Int64


@pytest.mark.unit
def test_ground_truth_contains_expected_anomalies():
    gen = ReconciliationDataGenerator(seed=42)
    _, _, _, df_gt = gen.generate(n_transactions=300)

    anomaly_types = set(df_gt["anomaly_type"].unique().to_list())
    expected = {"EXACT_MATCH", "SETTLEMENT_LAG", "FEE_DRIFT", "FX_SLIPPAGE"}

    assert expected.issubset(anomaly_types)
    assert len(df_gt) == 300
