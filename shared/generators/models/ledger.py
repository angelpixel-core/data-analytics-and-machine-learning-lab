"""Modelo de datos para el Core Ledger contable interno."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class LedgerEntry:
    entry_id: str
    account_id: str
    transaction_reference: str
    provider: str  # 'PAYPAL' | 'WISE'
    amount_cents: int  # En céntimos (positivo para INFLOW, negativo para OUTFLOW)
    currency: str
    direction: str  # 'INFLOW' | 'OUTFLOW'
    created_at: datetime
    status: str  # 'POSTED' | 'PENDING'
