"""Entidades de dominio para el motor de conciliación financiera."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class LedgerEntry:
    """Asiento contable registrado en el Core Ledger interno."""

    entry_id: str
    account_id: str
    transaction_reference: str
    provider: str
    amount_cents: int
    currency: str
    direction: str
    created_at: datetime
    status: str


@dataclass(slots=True)
class PayPalStatementRow:
    """Fila de liquidación reportada por el extracto de PayPal."""

    transaction_id: str
    reference_id: str
    date: datetime
    type: str
    gross_amount_cents: int
    fee_amount_cents: int
    net_amount_cents: int
    currency: str
    status: str


@dataclass(slots=True)
class WiseStatementRow:
    """Fila de liquidación cross-border reportada por Wise."""

    transfer_id: str
    merchant_reference: str
    created_on: datetime
    source_amount_cents: int
    source_currency: str
    target_amount_cents: int
    target_currency: str
    exchange_rate: float
    fee_cents: int
    status: str


@dataclass(slots=True)
class ReconciliationGroundTruth:
    """Registro de control de auditoría (Ground Truth) para validación determinista."""

    transaction_reference: str
    provider: str
    anomaly_type: str
    ledger_amount_cents: int | None
    provider_gross_cents: int | None
    expected_fee_cents: int | None
    actual_fee_cents: int | None
    fee_diff_cents: int | None
    lag_minutes: int | None
    fx_slippage_bps: int | None


@dataclass(frozen=True, slots=True)
class ReconciliationMatch:
    """Entidad resultado del cruce entre el Core Ledger y el extracto de pasarela."""

    transaction_reference: str
    ledger_entry_id: str | None
    provider_tx_id: str | None
    provider: str
    currency: str
    ledger_amount_cents: int
    provider_gross_cents: int
    provider_fee_cents: int
    provider_net_cents: int
    gross_variance_cents: int
    lag_hours: float
    audit_status: str
    action_required: str
