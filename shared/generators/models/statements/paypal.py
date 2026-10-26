"""Modelo de datos para extractos externos de PayPal."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class PayPalStatementRow:
    transaction_id: str
    reference_id: str | None
    date: datetime
    type: str  # 'General Payment', 'Fee', 'Transfer'
    gross_amount_cents: int
    fee_amount_cents: int  # Negativo (deducción)
    net_amount_cents: int
    currency: str
    status: str  # 'Completed', 'Denied', 'Pending'
