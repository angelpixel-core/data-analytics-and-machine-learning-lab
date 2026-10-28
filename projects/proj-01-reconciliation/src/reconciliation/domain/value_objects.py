"""Value Objects inmutables del dominio financiero.

# INFO: [SHARED-CANDIDATE] Money, Currency, SeverityLevel y OverallHealthStatus son
# candidatos directos para extraerse a `shared/domain/value_objects.py` cuando se
# implementen `proj-02-trading-anomaly` y `proj-03-credit-scoring`.
# TODO(shared-extraction): Promover Money y Currency al núcleo transversal `shared/domain/`.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Currency(StrEnum):
    """Códigos ISO-4217 soportados en operaciones cross-border."""

    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"
    ARS = "ARS"
    BRL = "BRL"
    MXN = "MXN"


class ProviderName(StrEnum):
    """Pasarelas de pago externas integradas con el Core Ledger."""

    PAYPAL = "PAYPAL"
    WISE = "WISE"
    NONE = "NONE"


class PaymentDirection(StrEnum):
    """Dirección contable del flujo de fondos."""

    INFLOW = "INFLOW"
    OUTFLOW = "OUTFLOW"


class AuditStatus(StrEnum):
    """Taxonomía canónica de estados de conciliación y anomalías."""

    EXACT_MATCH = "EXACT_MATCH"
    SETTLEMENT_LAG = "SETTLEMENT_LAG"
    FEE_DRIFT = "FEE_DRIFT"
    FX_SLIPPAGE = "FX_SLIPPAGE"
    ORPHAN_LEDGER = "ORPHAN_LEDGER"
    ORPHAN_PROVIDER = "ORPHAN_PROVIDER"


class SeverityLevel(StrEnum):
    """Niveles de severidad para reglas de monitoreo FinOps SLA."""

    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class OverallHealthStatus(StrEnum):
    """Estado consolidado de salud operativa de un lote auditado."""

    PASSED = "PASSED"
    WARNING = "WARNING"
    FAILED = "FAILED"


# INFO: [SHARED-CANDIDATE] Value Object de precisión entera en Minor Currency Units.
# TODO(shared-extraction): Extraer `Money` a `shared/domain/value_objects.py`.
@dataclass(frozen=True, slots=True)
class Money:
    """Representación monetaria inmutable en Minor Currency Units (céntimos enteros).

    Erradica los errores de redondeo de punto flotante IEEE 754 al almacenar
    y operar exclusivamente con enteros de 64 bits (`amount_cents`).
    """

    amount_cents: int
    currency: Currency = Currency.USD

    @property
    def decimal_amount(self) -> float:
        """Retorna el importe expresado en unidades mayores para visualización."""
        return self.amount_cents / 100.0

    def abs_cents(self) -> int:
        """Retorna el valor absoluto en céntimos."""
        return abs(self.amount_cents)

    def add(self, other: Money) -> Money:
        """Suma dos importes validando que compartan la misma divisa."""
        if self.currency != other.currency:
            raise ValueError(
                f"No se pueden sumar divisas distintas: {self.currency} vs {other.currency}"
            )
        return Money(amount_cents=self.amount_cents + other.amount_cents, currency=self.currency)

    def subtract(self, other: Money) -> Money:
        """Resta dos importes validando que compartan la misma divisa."""
        if self.currency != other.currency:
            raise ValueError(
                f"No se pueden restar divisas distintas: {self.currency} vs {other.currency}"
            )
        return Money(amount_cents=self.amount_cents - other.amount_cents, currency=self.currency)
