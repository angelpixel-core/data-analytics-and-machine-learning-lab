"""Router de FastAPI para ingesta asíncrona de webhooks de pasarelas y asientos contables."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, status

from reconciliation.interfaces.api.dtos import (
    LedgerMovementDTO,
    PayPalWebhookPayloadDTO,
    WiseWebhookPayloadDTO,
)

router = APIRouter(prefix="/webhooks", tags=["Streaming & Ingestion Webhooks"])

# Buffer de eventos recibidos en memoria (para trazabilidad en tiempo real)
_EVENT_LOG: list[dict[str, Any]] = []


@router.post(
    "/paypal",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Ingestar evento de liquidación de PayPal vía Webhook",
)
def ingest_paypal_webhook(payload: PayPalWebhookPayloadDTO) -> dict[str, Any]:
    """Valida el evento con Pydantic v2 en Rust y lo transforma al modelo de dominio."""
    domain_row = payload.to_domain()
    event_entry = {
        "event_id": payload.event_id,
        "provider": "PAYPAL",
        "reference": domain_row.reference_id,
        "gross_cents": domain_row.gross_amount_cents,
        "fee_cents": domain_row.fee_amount_cents,
        "net_cents": domain_row.net_amount_cents,
        "status": domain_row.status,
        "received_at": domain_row.date.isoformat(),
    }
    _EVENT_LOG.append(event_entry)

    return {
        "status": "ACKNOWLEDGED",
        "provider": "PAYPAL",
        "event_id": payload.event_id,
        "reference": domain_row.reference_id,
        "net_settlement_cents": domain_row.net_amount_cents,
    }


@router.post(
    "/wise",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Ingestar evento de transferencia cross-border de Wise vía Webhook",
)
def ingest_wise_webhook(payload: WiseWebhookPayloadDTO) -> dict[str, Any]:
    """Valida la transferencia en tiempo real con Pydantic v2 y la normaliza al dominio."""
    domain_row = payload.to_domain()
    event_entry = {
        "event_id": payload.event_id,
        "provider": "WISE",
        "reference": domain_row.merchant_reference,
        "source_cents": domain_row.source_amount_cents,
        "fee_cents": domain_row.fee_cents,
        "target_cents": domain_row.target_amount_cents,
        "exchange_rate": domain_row.exchange_rate,
        "status": domain_row.status,
        "received_at": domain_row.created_on.isoformat(),
    }
    _EVENT_LOG.append(event_entry)

    return {
        "status": "ACKNOWLEDGED",
        "provider": "WISE",
        "event_id": payload.event_id,
        "reference": domain_row.merchant_reference,
        "target_amount_cents": domain_row.target_amount_cents,
    }


@router.post(
    "/ledger",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Ingestar asiento contable emitido por el Core Banking Ledger",
)
def ingest_ledger_entry(payload: LedgerMovementDTO) -> dict[str, Any]:
    """Valida e incorpora un asiento contable en libros al buffer de auditoría."""
    domain_entry = payload.to_domain()
    event_entry = {
        "entry_id": domain_entry.entry_id,
        "provider": domain_entry.provider,
        "reference": domain_entry.transaction_reference,
        "amount_cents": domain_entry.amount_cents,
        "direction": domain_entry.direction,
        "currency": domain_entry.currency,
        "status": domain_entry.status,
        "received_at": domain_entry.created_at.isoformat(),
    }
    _EVENT_LOG.append(event_entry)

    return {
        "status": "ACKNOWLEDGED",
        "entry_id": domain_entry.entry_id,
        "reference": domain_entry.transaction_reference,
        "direction": domain_entry.direction,
    }


@router.get(
    "/events",
    summary="Consultar eventos y transacciones encoladas en el buffer de ingesta",
)
def list_buffered_events() -> list[dict[str, Any]]:
    """Devuelve el historial en tiempo real de eventos procesados en la sesión actual."""
    return _EVENT_LOG
