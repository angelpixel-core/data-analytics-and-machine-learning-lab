"""Router de FastAPI para evaluación de SLAs y guardrails operativos FinOps."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException

from reconciliation.finops_monitoring import EvaluateFinOpsGuardrailsCommand
from reconciliation.interfaces.api.dependencies import get_container, get_project_root
from reconciliation.interfaces.api.dtos import (
    FinOpsGuardrailsResponseDTO,
    FinOpsRuleEvaluationDTO,
)
from reconciliation.interfaces.cli.container import ReconciliationContainer

router = APIRouter(prefix="/finops", tags=["FinOps SLA Guardrails"])


@router.get(
    "/guardrails",
    response_model=FinOpsGuardrailsResponseDTO,
    summary="Evaluar guardrails FinOps y determinar estado operativo del lote",
)
def evaluate_guardrails(
    container: ReconciliationContainer = Depends(get_container),
    project_root: Path = Depends(get_project_root),
) -> FinOpsGuardrailsResponseDTO:
    """Evalúa los 4 SLAs contractuales y reporta necesidad de paging ante incidentes."""
    try:
        command = EvaluateFinOpsGuardrailsCommand(base_dir=project_root)
        report, _payload_path, _exit_code = container.evaluate_guardrails_handler.handle(command)

        rule_dtos = [
            FinOpsRuleEvaluationDTO(
                rule_id=r.rule_id,
                rule_name=r.rule_name,
                passed=r.passed,
                actual_value=round(r.actual_value, 4),
                threshold_value=round(r.threshold_value, 4),
                unit=r.unit,
                delta_pct=round(r.delta_pct, 2),
                capital_at_risk_usd=round(r.capital_at_risk_usd, 2),
                severity=r.severity,
                recommended_action=r.recommended_action,
            )
            for r in report.rules
        ]

        requires_paging = report.overall_status in ("WARNING", "FAILED")

        return FinOpsGuardrailsResponseDTO(
            overall_status=report.overall_status,
            stp_rate=report.stp_rate,
            total_records=report.total_records,
            net_variance_usd=report.net_variance_usd,
            orphan_count=report.orphan_ledger_count,
            requires_immediate_paging=requires_paging,
            rules=rule_dtos,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error evaluando guardrails: {exc}") from exc
