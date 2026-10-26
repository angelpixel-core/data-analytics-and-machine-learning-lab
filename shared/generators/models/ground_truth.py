"""Modelo de datos para el Ground Truth de conciliación financiera (auditoría)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ReconciliationGroundTruth:
    transaction_reference: str
    provider: str  # 'PAYPAL' | 'WISE'
    # Anomaly types: 'EXACT_MATCH', 'SETTLEMENT_LAG', 'FEE_DRIFT',
    # 'FX_SLIPPAGE', 'ORPHAN_LEDGER', 'ORPHAN_PROVIDER'
    anomaly_type: str
    ledger_amount_cents: int | None
    provider_gross_cents: int | None
    expected_fee_cents: int | None
    actual_fee_cents: int | None
    fee_diff_cents: int | None
    lag_minutes: int | None
    fx_slippage_bps: int | None  # Puntos básicos de desvío cambiario (1 bps = 0.01%)
