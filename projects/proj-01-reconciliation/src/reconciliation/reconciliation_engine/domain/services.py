"""Servicios de dominio puros para clasificación de discrepancias contables."""

from __future__ import annotations

from reconciliation.shared_kernel.domain.value_objects import AuditStatus

ACTION_MAPPINGS: dict[str, str] = {
    AuditStatus.EXACT_MATCH: "None - Settled",
    AuditStatus.ORPHAN_LEDGER: "Investigate missing webhook",
    AuditStatus.FEE_DRIFT: "Review gateway fee tier",
    AuditStatus.FX_SLIPPAGE: "Check FX conversion rate",
    AuditStatus.SETTLEMENT_LAG: "Monitor settlement delay",
    AuditStatus.ORPHAN_PROVIDER: "Imputar Saldo No Identificado",
}


def classify_audit_movement(
    ledger_amount_cents: int,
    provider: str,
    gross_cents: int,
    fee_cents: int,
    lag_hours: float,
) -> tuple[str, str]:
    """Clasificación determinista de un movimiento financiero y su acción operativa."""
    if ledger_amount_cents == 0:
        status = AuditStatus.ORPHAN_PROVIDER.value
    elif provider == "NONE" or gross_cents == 0:
        status = AuditStatus.ORPHAN_LEDGER.value
    else:
        gross_variance_cents = abs(ledger_amount_cents) - abs(gross_cents)
        if abs(gross_variance_cents) > 100:  # > $1.00 USD
            status = AuditStatus.FX_SLIPPAGE.value
        elif abs(fee_cents) > (abs(ledger_amount_cents) * 0.05):  # > 5% fee tier
            status = AuditStatus.FEE_DRIFT.value
        elif lag_hours > 24.0:  # > 24 hours lag
            status = AuditStatus.SETTLEMENT_LAG.value
        else:
            status = AuditStatus.EXACT_MATCH.value

    action = ACTION_MAPPINGS.get(status, "Unknown Action")
    return status, action
