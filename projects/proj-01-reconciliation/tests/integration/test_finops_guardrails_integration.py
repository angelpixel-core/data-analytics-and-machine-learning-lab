"""Integration tests for FinOps SLA Guardrails reading Parquet and exporting alert artifacts."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from reconciliation.application.commands import EvaluateFinOpsGuardrailsCommand
from reconciliation.interfaces.cli.container import build_container


@pytest.mark.integration
@pytest.mark.reconciliation
def test_run_finops_guardrails_exports_webhook_payload() -> None:
    """Valida la ejecución sobre reconciled_movements.parquet y exportación JSON multi-canal."""
    proj_root = Path(__file__).resolve().parents[2]
    processed_parquet = proj_root / "data" / "processed" / "reconciled_movements.parquet"
    if not processed_parquet.exists():
        pytest.skip("reconciled_movements.parquet no existe aún; requiere ejecución previa.")

    container = build_container()
    command = EvaluateFinOpsGuardrailsCommand(
        base_dir=proj_root,
    )

    report, payload_path, exit_code = container.evaluate_guardrails_handler.handle(command)

    assert report.total_records == 1500
    assert round(report.stp_rate, 2) == 0.70
    assert report.overall_status in ("WARNING", "FAILED")

    payload_file = proj_root / "data" / "processed" / "latest_alert_payload.json"
    assert payload_file.exists()

    with open(payload_file, encoding="utf-8") as f:
        data = json.load(f)

    assert data["metadata"]["domain"] == "fintech-reconciliation-proj-01"
    assert "slack_block_kit" in data
    assert "teams_adaptive_card" in data
    assert "whatsapp_cloud_template" in data
