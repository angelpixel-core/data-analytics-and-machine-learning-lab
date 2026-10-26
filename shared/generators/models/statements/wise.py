"""Modelo de datos para extractos externos multidivisa de Wise."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class WiseStatementRow:
    transfer_id: str
    merchant_reference: str | None
    created_on: datetime
    source_amount_cents: int
    source_currency: str
    target_amount_cents: int
    target_currency: str
    exchange_rate: float
    fee_cents: int
    status: str  # 'COMPLETED', 'PROCESSING', 'CANCELLED'
