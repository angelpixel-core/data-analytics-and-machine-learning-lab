"""DTOs de entrada validados en runtime con Pydantic v2 para pasarelas y Core Ledger."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from reconciliation.reconciliation_engine.domain.entities import (
    LedgerEntry,
    PayPalStatementRow,
    WiseStatementRow,
)
from reconciliation.shared_kernel import Currency, ProviderName


class PayPalWebhookPayloadDTO(BaseModel):
    """Payload de notificación de evento de liquidación de PayPal en runtime."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    event_id: str = Field(min_length=5, description="ID único del evento webhook")
    event_type: str = Field(default="PAYMENT.CAPTURE.COMPLETED")
    transaction_id: str = Field(min_length=5, description="ID de transacción PayPal")
    reference: str = Field(min_length=3, description="Referencia unificada de conciliación")
    amount_cents: int = Field(gt=0, description="Monto bruto en céntimos enteros")
    fee_cents: int = Field(description="Comisión retenida en céntimos")
    currency: Currency = Field(default=Currency.USD)
    status: str = Field(default="COMPLETED")
    timestamp: datetime = Field(description="Timestamp de liquidación de PayPal")

    @field_validator("fee_cents")
    @classmethod
    def validate_fee_reasonable(cls, v: int, info) -> int:
        """La comisión retenida no puede exceder el monto bruto de la transacción."""
        gross = info.data.get("amount_cents")
        if gross is not None and abs(v) > gross:
            msg = f"La comisión ({v}) no puede superar el monto bruto ({gross})"
            raise ValueError(msg)
        return v

    def to_domain(self) -> PayPalStatementRow:
        """Mapeo defensivo de DTO validado en Pydantic a Entidad inmutable de Dominio."""
        normalized_fee = -abs(self.fee_cents) if self.fee_cents != 0 else 0
        net_cents = self.amount_cents + normalized_fee
        return PayPalStatementRow(
            transaction_id=self.transaction_id,
            reference_id=self.reference,
            date=self.timestamp,
            type=self.event_type,
            gross_amount_cents=self.amount_cents,
            fee_amount_cents=normalized_fee,
            net_amount_cents=net_cents,
            currency=str(self.currency),
            status=self.status,
        )


class WiseWebhookPayloadDTO(BaseModel):
    """Payload de notificación de transferencia cross-border de Wise en runtime."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    event_id: str = Field(min_length=5, description="ID único del evento webhook")
    transfer_id: str = Field(min_length=5, description="ID de transferencia Wise")
    reference: str = Field(min_length=3, description="Merchant reference para conciliación")
    amount_cents: int = Field(gt=0, description="Monto en moneda origen en céntimos")
    fee_cents: int = Field(ge=0, description="Comisión en céntimos enteros positivos")
    source_currency: Currency = Field(default=Currency.USD)
    target_currency: Currency = Field(default=Currency.USD)
    exchange_rate: float = Field(default=1.0, gt=0, description="Tipo de cambio aplicado")
    status: str = Field(default="outgoing_payment_sent")
    timestamp: datetime = Field(description="Timestamp del despacho del pago en Wise")

    def to_domain(self) -> WiseStatementRow:
        """Mapeo defensivo de DTO validado en Pydantic a Entidad inmutable de Dominio."""
        target_amount = int(round(self.amount_cents * self.exchange_rate))
        return WiseStatementRow(
            transfer_id=self.transfer_id,
            merchant_reference=self.reference,
            created_on=self.timestamp,
            source_amount_cents=self.amount_cents,
            source_currency=str(self.source_currency),
            target_amount_cents=target_amount,
            target_currency=str(self.target_currency),
            exchange_rate=self.exchange_rate,
            fee_cents=self.fee_cents,
            status=self.status,
        )


class LedgerMovementDTO(BaseModel):
    """Payload de asiento contable del Core Ledger para ingesta o streaming."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    entry_id: str = Field(min_length=3, description="ID único del asiento en Core Ledger")
    account_id: str = Field(default="ACC-OPERATING-01")
    reference: str = Field(min_length=3, description="Referencia de la transacción")
    provider: ProviderName = Field(description="Pasarela de pago asociada")
    amount_cents: int = Field(gt=0, description="Monto nominal en céntimos positivos")
    currency: Currency = Field(default=Currency.USD)
    direction: str = Field(pattern="^(CREDIT|DEBIT|INFLOW|OUTFLOW)$")
    status: str = Field(default="POSTED")
    timestamp: datetime = Field(description="Timestamp contable del asiento")

    def to_domain(self) -> LedgerEntry:
        """Mapeo defensivo de DTO validado a Entidad inmutable de Dominio."""
        return LedgerEntry(
            entry_id=self.entry_id,
            account_id=self.account_id,
            transaction_reference=self.reference,
            provider=str(self.provider),
            amount_cents=self.amount_cents,
            currency=str(self.currency),
            direction=self.direction,
            created_at=self.timestamp,
            status=self.status,
        )
