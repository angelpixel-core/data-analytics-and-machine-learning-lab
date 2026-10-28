"""Suite de pruebas para el motor de monitoreo FinOps (SLA Guardrails) en Clean Architecture."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import polars as pl
import pytest
from reconciliation.application.commands import EvaluateFinOpsGuardrailsCommand
from reconciliation.domain.entities import FinOpsThresholds
from reconciliation.infrastructure.notifications import MultiChannelWebhookAdapter
from reconciliation.infrastructure.persistence import DuckDBAdapter
from reconciliation.interfaces.cli.container import build_container


def _make_synthetic_reconciled_df(
    statuses: list[str],
    variances_cents: list[int] | None = None,
    fees_cents: list[int] | None = None,
    timestamps: list[datetime] | None = None,
) -> pl.DataFrame:
    n = len(statuses)
    vars_c = variances_cents or [0] * n
    fees_c = fees_cents or [-100] * n
    ts_list = timestamps or [datetime(2026, 1, 15, 10, i % 59, 0) for i in range(n)]
    return pl.DataFrame(
        {
            "transaction_reference": [f"TX-{1000 + i}" for i in range(n)],
            "provider": ["PAYPAL" if i % 2 == 0 else "WISE" for i in range(n)],
            "currency": ["USD"] * n,
            "ledger_timestamp": ts_list,
            "ledger_amount_cents": [10000] * n,
            "provider_gross_cents": [10000] * n,
            "provider_fee_cents": fees_c,
            "gross_variance_cents": vars_c,
            "audit_status": statuses,
        }
    )


@pytest.mark.unit
@pytest.mark.reconciliation
def test_load_thresholds_from_config_file() -> None:
    """Verifica que el archivo config/finops_thresholds.json se cargue en la entidad de dominio."""
    cfg_path = Path("projects/proj-01-reconciliation/config/finops_thresholds.json")
    thresholds = FinOpsThresholds.from_json_file(cfg_path)

    assert thresholds.min_stp_rate == 0.80
    assert thresholds.max_net_variance_usd == 10000.0
    assert thresholds.max_orphan_count == 5
    assert thresholds.max_fee_drift_percentage == 0.05
    assert thresholds.alert_channels.slack_channel == "#finops-reconciliation-alerts"


@pytest.mark.unit
@pytest.mark.reconciliation
def test_guardrails_healthy_batch_passes_all_slas() -> None:
    """Un lote con 95% de EXACT_MATCH y varianza mínima debe resultar en estado PASSED."""
    statuses = ["EXACT_MATCH"] * 95 + ["SETTLEMENT_LAG"] * 5
    df = _make_synthetic_reconciled_df(statuses=statuses)
    thresholds = FinOpsThresholds()

    report = DuckDBAdapter().evaluate_guardrails_dataframe(df, thresholds=thresholds)

    assert report.overall_status == "PASSED"
    assert report.stp_rate == 0.95
    assert all(rule.passed for rule in report.rules)
    assert all(rule.severity == "INFO" for rule in report.rules)


@pytest.mark.unit
@pytest.mark.reconciliation
def test_guardrails_detect_warning_and_critical_breaches() -> None:
    """Verifica que la caída de STP, exceso de varianza y ráfaga de huérfanos disparen CRITICAL."""
    statuses = ["EXACT_MATCH"] * 3 + ["ORPHAN_LEDGER"] * 6 + ["FEE_DRIFT"] * 1
    variances = [0, 0, 0] + [1_200_000] * 6 + [50_000]
    df = _make_synthetic_reconciled_df(statuses=statuses, variances_cents=variances)

    report = DuckDBAdapter().evaluate_guardrails_dataframe(df, thresholds=FinOpsThresholds())
    payload = MultiChannelWebhookAdapter().build_payload(report)

    assert report.overall_status == "FAILED"
    rule_map = {r.rule_id: r for r in report.rules}
    assert rule_map["SLA-01-STP-RATE"].severity == "CRITICAL"
    assert rule_map["SLA-02-NET-VARIANCE"].severity == "CRITICAL"
    assert rule_map["SLA-03-ORPHAN-SURGE"].severity == "CRITICAL"
    assert rule_map["SLA-04-FEE-DRIFT"].severity == "WARNING"

    slack_payload = payload["slack_block_kit"]
    assert isinstance(slack_payload, dict)
    assert "<!channel>" in str(slack_payload["text"])
    assert "whatsapp_cloud_template" in payload


@pytest.mark.integration
@pytest.mark.reconciliation
def test_run_finops_guardrails_exports_webhook_payload() -> None:
    """Valida la ejecución sobre reconciled_movements.parquet y exportación JSON multi-canal."""
    base_dir = Path("projects/proj-01-reconciliation")
    container = build_container()
    report, payload_path, exit_code = container.evaluate_guardrails_handler.handle(
        EvaluateFinOpsGuardrailsCommand(base_dir=base_dir, fail_on_warning=False)
    )

    assert payload_path.exists()
    data = json.loads(payload_path.read_text(encoding="utf-8"))
    assert "slack_block_kit" in data
    assert "teams_adaptive_card" in data
    assert "whatsapp_cloud_template" in data
    assert data["metadata"]["overall_status"] == report.overall_status
    assert report.total_records >= 1500
    assert exit_code == 0
