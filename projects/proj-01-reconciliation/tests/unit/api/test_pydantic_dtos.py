"""Unit tests for API DTOs and Pydantic v2 runtime contracts."""

from datetime import datetime

import pytest
from pydantic import ValidationError
from reconciliation.interfaces.api.dtos import (
    FinOpsGuardrailsResponseDTO,
    LedgerMovementDTO,
    PayPalWebhookPayloadDTO,
    ReconciliationRunResponseDTO,
    WiseWebhookPayloadDTO,
)
from reconciliation.shared_kernel import Currency, ProviderName


@pytest.mark.unit
def test_paypal_webhook_payload_valid_and_domain_mapping() -> None:
    """Valida la deserialización de PayPal y su conversión a entidad de dominio."""
    raw = {
        "event_id": "EVT-PAYPAL-10001",
        "event_type": "PAYMENT.CAPTURE.COMPLETED",
        "transaction_id": "PP-TX-9999",
        "reference": "TX-10001",
        "amount_cents": 10000,
        "fee_cents": -300,
        "currency": "USD",
        "status": "COMPLETED",
        "timestamp": "2026-01-15T10:00:00Z",
    }
    dto = PayPalWebhookPayloadDTO.model_validate(raw)
    assert dto.amount_cents == 10000
    assert dto.fee_cents == -300
    assert dto.currency == Currency.USD

    domain_entity = dto.to_domain()
    assert domain_entity.transaction_id == "PP-TX-9999"
    assert domain_entity.reference_id == "TX-10001"
    assert domain_entity.gross_amount_cents == 10000
    assert domain_entity.fee_amount_cents == -300
    assert domain_entity.net_amount_cents == 9700


@pytest.mark.unit
def test_paypal_webhook_payload_rejects_excessive_fee() -> None:
    """Valida que una comisión superior al monto bruto sea interceptada por el validador."""
    raw = {
        "event_id": "EVT-PAYPAL-10002",
        "transaction_id": "PP-TX-9998",
        "reference": "TX-10002",
        "amount_cents": 1000,
        "fee_cents": -5000,  # 5000 > 1000 -> Inválido
        "currency": "USD",
        "timestamp": "2026-01-15T10:00:00Z",
    }
    with pytest.raises(ValidationError, match="no puede superar el monto bruto"):
        PayPalWebhookPayloadDTO.model_validate(raw)


@pytest.mark.unit
def test_wise_webhook_payload_valid_and_domain_mapping() -> None:
    """Valida la deserialización de una transferencia Wise y cálculo de monto destino."""
    raw = {
        "event_id": "EVT-WISE-20001",
        "transfer_id": "WISE-TR-8888",
        "reference": "TX-20001",
        "amount_cents": 50000,
        "fee_cents": 1200,
        "source_currency": "EUR",
        "target_currency": "USD",
        "exchange_rate": 1.085,
        "status": "outgoing_payment_sent",
        "timestamp": "2026-01-15T12:30:00Z",
    }
    dto = WiseWebhookPayloadDTO.model_validate(raw)
    assert dto.source_currency == Currency.EUR
    assert dto.exchange_rate == 1.085

    entity = dto.to_domain()
    assert entity.transfer_id == "WISE-TR-8888"
    assert entity.source_amount_cents == 50000
    assert entity.fee_cents == 1200
    assert entity.target_amount_cents == int(round(50000 * 1.085))


@pytest.mark.unit
def test_wise_webhook_payload_rejects_negative_amount_or_bad_currency() -> None:
    """Valida que montos menores o iguales a cero o divisas no canónicas sean rechazados."""
    with pytest.raises(ValidationError):
        WiseWebhookPayloadDTO.model_validate(
            {
                "event_id": "EVT-WISE-20002",
                "transfer_id": "WISE-TR-8889",
                "reference": "TX-20002",
                "amount_cents": -100,  # Inválido
                "fee_cents": 50,
                "source_currency": "USD",
                "timestamp": "2026-01-15T12:30:00Z",
            }
        )

    with pytest.raises(ValidationError):
        WiseWebhookPayloadDTO.model_validate(
            {
                "event_id": "EVT-WISE-20002",
                "transfer_id": "WISE-TR-8889",
                "reference": "TX-20002",
                "amount_cents": 1000,
                "fee_cents": 50,
                "source_currency": "CRYPTO_XYZ",  # Divisa desconocida
                "timestamp": "2026-01-15T12:30:00Z",
            }
        )


@pytest.mark.unit
def test_ledger_movement_dto_direction_and_forbid_extra_fields() -> None:
    """Valida que la dirección sea CREDIT/DEBIT y que campos desconocidos sean prohibidos."""
    raw = {
        "entry_id": "LEDGER-001",
        "reference": "TX-30001",
        "provider": "PAYPAL",
        "amount_cents": 25000,
        "currency": "USD",
        "direction": "CREDIT",
        "timestamp": "2026-01-15T09:00:00Z",
    }
    dto = LedgerMovementDTO.model_validate(raw)
    assert dto.provider == ProviderName.PAYPAL
    assert dto.direction == "CREDIT"

    entity = dto.to_domain()
    assert entity.amount_cents == 25000
    assert entity.direction == "CREDIT"

    # Rechazar campos extra no reconocidos
    raw_with_extra = dict(raw, unauthorized_token="hacker_payload")
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        LedgerMovementDTO.model_validate(raw_with_extra)


@pytest.mark.unit
def test_response_dtos_serialization_to_json() -> None:
    """Valida la serialización de respuestas del Control Plane a JSON nativo."""
    run_resp = ReconciliationRunResponseDTO(
        run_id="f47ac10b-58cc-4372-a567-0e02b2c3d479",
        status="SUCCESS",
        total_records=1500,
        stp_rate=0.705,
        net_variance_usd=3591.44,
        execution_time_ms=124.5,
        checksum_sha256="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        storage_engine="PARQUET_FALLBACK",
        timestamp=datetime.now(),
    )
    json_str = run_resp.model_dump_json()
    assert "f47ac10b" in json_str
    assert "3591.44" in json_str

    guardrails_resp = FinOpsGuardrailsResponseDTO(
        overall_status="WARNING",
        stp_rate=0.705,
        total_records=1500,
        net_variance_usd=3591.44,
        orphan_count=41,
        requires_immediate_paging=False,
        rules=[],
    )
    assert guardrails_resp.overall_status == "WARNING"
