"""Integration tests for FastAPI Control Plane and Webhook endpoints."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from reconciliation.interfaces.api.app import app


@pytest.fixture(scope="module")
def client() -> TestClient:
    """Fixture de cliente de pruebas para la API de FastAPI."""
    return TestClient(app)


@pytest.mark.integration
def test_health_check_endpoint(client: TestClient) -> None:
    """Valida el endpoint de salud del sistema /health."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "HEALTHY"
    assert data["product"] == "fintech-reconciliation-engine"
    assert "version" in data


@pytest.mark.integration
def test_root_redirects_to_docs(client: TestClient) -> None:
    """Valida que la raíz / redirija a la documentación Swagger OpenAPI /docs."""
    response = client.get("/", follow_redirects=False)
    assert response.status_code in (302, 307)
    assert response.headers["location"] == "/docs"


@pytest.mark.integration
def test_reconciliation_run_batch_endpoint(client: TestClient) -> None:
    """Valida el endpoint POST /api/v1/reconciliation/run disparando el motor analítico DuckDB."""
    response = client.post("/api/v1/reconciliation/run")
    assert response.status_code == 200
    data = response.json()
    assert "run_id" in data
    assert data["total_records"] == 1500
    assert 0.60 <= data["stp_rate"] <= 0.85
    assert data["execution_time_ms"] > 0
    assert data["status"] in ("SUCCESS", "WARNING")


@pytest.mark.integration
def test_reconciliation_summary_endpoint(client: TestClient) -> None:
    """Valida el endpoint GET /api/v1/reconciliation/summary."""
    response = client.get("/api/v1/reconciliation/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["total_records"] >= 1500
    statuses = {item["audit_status"] for item in data["items"]}
    assert "EXACT_MATCH" in statuses
    assert "FEE_DRIFT" in statuses
    assert "SETTLEMENT_LAG" in statuses


@pytest.mark.integration
def test_reconciliation_rankings_endpoint(client: TestClient) -> None:
    """Valida el endpoint GET /api/v1/reconciliation/rankings con parámetros top_n y limit."""
    response = client.get("/api/v1/reconciliation/rankings?top_n=2&limit=4")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 4
    assert all(item["rank"] <= 2 for item in data)


@pytest.mark.integration
def test_finops_guardrails_endpoint(client: TestClient) -> None:
    """Valida el endpoint GET /api/v1/finops/guardrails."""
    response = client.get("/api/v1/finops/guardrails")
    assert response.status_code == 200
    data = response.json()
    assert data["overall_status"] in ("WARNING", "FAILED")
    assert len(data["rules"]) == 4
    assert "requires_immediate_paging" in data


@pytest.mark.integration
def test_download_excel_report(client: TestClient) -> None:
    """Valida la descarga del libro institucional de auditoría Excel."""
    response = client.get("/api/v1/reports/excel")
    assert response.status_code == 200
    assert "spreadsheetml.sheet" in response.headers["content-type"]
    assert len(response.content) > 1000


@pytest.mark.integration
def test_view_rca_html_report(client: TestClient) -> None:
    """Valida la obtención del reporte estático interactivo HTML de RCA."""
    response = client.get("/api/v1/reports/rca-html")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Marimo" in response.text or "html" in response.text.lower()


@pytest.mark.integration
def test_paypal_webhook_ingestion_and_validation(client: TestClient) -> None:
    """Valida la recepción de webhooks de PayPal y el rechazo estricto (422)."""
    # 1. Payload válido -> 202 Accepted
    valid_payload = {
        "event_id": "EVT-PP-HTTP-001",
        "event_type": "PAYMENT.CAPTURE.COMPLETED",
        "transaction_id": "PP-TX-HTTP-001",
        "reference": "TX-HTTP-001",
        "amount_cents": 15000,
        "fee_cents": -450,
        "currency": "USD",
        "status": "COMPLETED",
        "timestamp": "2026-01-15T10:00:00Z",
    }
    res_ok = client.post("/api/v1/webhooks/paypal", json=valid_payload)
    assert res_ok.status_code == 202
    assert res_ok.json()["status"] == "ACKNOWLEDGED"
    assert res_ok.json()["net_settlement_cents"] == 14550

    # 2. Payload inválido (comisión superior al bruto) -> 422 Unprocessable Entity
    invalid_fee = dict(valid_payload, fee_cents=-20000)
    res_bad = client.post("/api/v1/webhooks/paypal", json=invalid_fee)
    assert res_bad.status_code == 422


@pytest.mark.integration
def test_wise_webhook_ingestion(client: TestClient) -> None:
    """Valida la recepción y conversión de webhooks de Wise."""
    payload = {
        "event_id": "EVT-WISE-HTTP-001",
        "transfer_id": "WISE-TR-HTTP-001",
        "reference": "TX-HTTP-002",
        "amount_cents": 30000,
        "fee_cents": 600,
        "source_currency": "EUR",
        "target_currency": "USD",
        "exchange_rate": 1.10,
        "status": "outgoing_payment_sent",
        "timestamp": "2026-01-15T11:00:00Z",
    }
    res = client.post("/api/v1/webhooks/wise", json=payload)
    assert res.status_code == 202
    data = res.json()
    assert data["status"] == "ACKNOWLEDGED"
    assert data["target_amount_cents"] == 33000


@pytest.mark.integration
def test_ledger_movement_ingestion_and_events_listing(client: TestClient) -> None:
    """Valida la ingesta de asientos del Core Ledger y la consulta del buffer de eventos."""
    ledger_payload = {
        "entry_id": "LEDGER-HTTP-001",
        "reference": "TX-HTTP-003",
        "provider": "PAYPAL",
        "amount_cents": 5000,
        "direction": "CREDIT",
        "currency": "USD",
        "timestamp": "2026-01-15T09:00:00Z",
    }
    res_post = client.post("/api/v1/webhooks/ledger", json=ledger_payload)
    assert res_post.status_code == 202
    assert res_post.json()["status"] == "ACKNOWLEDGED"

    res_events = client.get("/api/v1/webhooks/events")
    assert res_events.status_code == 200
    events = res_events.json()
    assert len(events) >= 3
    event_refs = [e.get("reference") for e in events]
    assert "TX-HTTP-001" in event_refs
    assert "TX-HTTP-002" in event_refs
    assert "TX-HTTP-003" in event_refs


@pytest.mark.integration
def test_get_audit_runs_endpoint(client: TestClient) -> None:
    """Valida la consulta histórica de auditoría transaccional de corridas."""
    # Disparar una corrida primero
    client.post("/api/v1/reconciliation/run")

    # Consultar historial de auditoría
    res = client.get("/api/v1/reconciliation/audit-runs?limit=5")
    assert res.status_code == 200
    runs = res.json()
    assert isinstance(runs, list)
    assert len(runs) >= 1

    first_run = runs[0]
    assert "run_id" in first_run
    assert "checksum_sha256" in first_run
    assert len(first_run["checksum_sha256"]) == 64
    assert first_run["storage_engine"] in ["POSTGRESQL", "PARQUET_FALLBACK"]
