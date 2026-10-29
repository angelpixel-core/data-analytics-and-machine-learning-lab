"""Servicios de dominio puros para evaluación matemática de SLAs FinOps."""

from __future__ import annotations

from datetime import UTC, datetime

from reconciliation.finops_monitoring.domain.entities import (
    FinOpsThresholds,
    GuardrailReport,
    RuleEvaluation,
)
from reconciliation.finops_monitoring.domain.value_objects import (
    OverallHealthStatus,
    SeverityLevel,
)


def evaluate_sla_rules(
    *,
    total_records: int,
    exact_matches: int,
    net_variance_usd: float,
    abs_exposure_usd: float,
    orphan_ledger_count: int,
    orphan_exposure_usd: float,
    max_hourly_orphan_surge: int,
    fee_drift_count: int,
    fee_drift_exposure_usd: float,
    thresholds: FinOpsThresholds | None = None,
) -> GuardrailReport:
    """Evalúa los 4 SLA Gates matemáticos sobre métricas agregadas del dominio."""
    cfg = thresholds or FinOpsThresholds()

    stp_rate = (exact_matches / total_records) if total_records > 0 else 1.0
    fee_drift_share = (fee_drift_count / total_records) if total_records > 0 else 0.0

    rules: list[RuleEvaluation] = []

    # Regla 1: Tasa STP Crítica
    stp_delta_pct = (
        ((stp_rate - cfg.min_stp_rate) / cfg.min_stp_rate) * 100.0 if cfg.min_stp_rate > 0 else 0.0
    )
    if stp_rate < cfg.critical_stp_rate:
        stp_sev = SeverityLevel.CRITICAL.value
    elif stp_rate < cfg.min_stp_rate:
        stp_sev = SeverityLevel.WARNING.value
    else:
        stp_sev = SeverityLevel.INFO.value

    rules.append(
        RuleEvaluation(
            rule_id="SLA-01-STP-RATE",
            rule_name="Straight-Through Processing (STP) Rate",
            actual_value=round(stp_rate * 100.0, 2),
            threshold_value=round(cfg.min_stp_rate * 100.0, 2),
            unit="%",
            delta_pct=round(stp_delta_pct, 2),
            capital_at_risk_usd=round(abs_exposure_usd, 2),
            severity=stp_sev,
            passed=stp_sev == SeverityLevel.INFO.value,
            recommended_action=(
                "Auditar reglas de normalización y desvíos FX/Fee en pasarelas"
                if stp_sev != SeverityLevel.INFO.value
                else "Dentro del SLA operativo"
            ),
        )
    )

    # Regla 2: Exposición Neta Acumulada
    abs_net_var = abs(net_variance_usd)
    var_delta_pct = (
        ((abs_net_var - cfg.max_net_variance_usd) / cfg.max_net_variance_usd) * 100.0
        if cfg.max_net_variance_usd > 0
        else 0.0
    )
    if abs_net_var > cfg.critical_net_variance_usd:
        var_sev = SeverityLevel.CRITICAL.value
    elif abs_net_var > cfg.max_net_variance_usd:
        var_sev = SeverityLevel.WARNING.value
    else:
        var_sev = SeverityLevel.INFO.value

    rules.append(
        RuleEvaluation(
            rule_id="SLA-02-NET-VARIANCE",
            rule_name="Maximum Net Reconciliation Variance",
            actual_value=round(abs_net_var, 2),
            threshold_value=round(cfg.max_net_variance_usd, 2),
            unit="USD",
            delta_pct=round(var_delta_pct, 2),
            capital_at_risk_usd=round(abs_net_var, 2),
            severity=var_sev,
            passed=var_sev == SeverityLevel.INFO.value,
            recommended_action=(
                "Escalar a Tesorería y congelar liquidación de lotes con FX_SLIPPAGE"
                if var_sev != SeverityLevel.INFO.value
                else "Exposición neta bajo control"
            ),
        )
    )

    # Regla 3: Conteo y Ráfaga de Huérfanos (Orphan Ledger / Webhook Surge)
    orphan_delta_pct = (
        ((orphan_ledger_count - cfg.max_orphan_count) / cfg.max_orphan_count) * 100.0
        if cfg.max_orphan_count > 0
        else 0.0
    )
    if (
        orphan_ledger_count > cfg.critical_orphan_count
        or max_hourly_orphan_surge >= cfg.max_hourly_orphan_surge * 2
    ):
        orph_sev = SeverityLevel.CRITICAL.value
    elif (
        orphan_ledger_count > cfg.max_orphan_count
        or max_hourly_orphan_surge >= cfg.max_hourly_orphan_surge
    ):
        orph_sev = SeverityLevel.WARNING.value
    else:
        orph_sev = SeverityLevel.INFO.value

    rules.append(
        RuleEvaluation(
            rule_id="SLA-03-ORPHAN-SURGE",
            rule_name="Orphan Ledger Count & Webhook Surge",
            actual_value=float(orphan_ledger_count),
            threshold_value=float(cfg.max_orphan_count),
            unit="txs",
            delta_pct=round(orphan_delta_pct, 2),
            capital_at_risk_usd=round(orphan_exposure_usd, 2),
            severity=orph_sev,
            passed=orph_sev == SeverityLevel.INFO.value,
            recommended_action=(
                f"Inspeccionar Dead-Letter Queue (DLQ); pico horario={max_hourly_orphan_surge}h"
                if orph_sev != SeverityLevel.INFO.value
                else "Sin pérdida de webhooks detectada"
            ),
        )
    )

    # Regla 4: Violación Contractual de Comisiones (Fee Drift Volume Share)
    fee_delta_pct = (
        ((fee_drift_share - cfg.max_fee_drift_volume_share) / cfg.max_fee_drift_volume_share)
        * 100.0
        if cfg.max_fee_drift_volume_share > 0
        else 0.0
    )
    if fee_drift_share > cfg.critical_fee_drift_volume_share:
        fee_sev = SeverityLevel.CRITICAL.value
    elif fee_drift_share > cfg.max_fee_drift_volume_share:
        fee_sev = SeverityLevel.WARNING.value
    else:
        fee_sev = SeverityLevel.INFO.value

    rules.append(
        RuleEvaluation(
            rule_id="SLA-04-FEE-DRIFT",
            rule_name="Gateway Fee Drift Share (>5.0% Fee Tier)",
            actual_value=round(fee_drift_share * 100.0, 2),
            threshold_value=round(cfg.max_fee_drift_volume_share * 100.0, 2),
            unit="%",
            delta_pct=round(fee_delta_pct, 2),
            capital_at_risk_usd=round(fee_drift_exposure_usd, 2),
            severity=fee_sev,
            passed=fee_sev == SeverityLevel.INFO.value,
            recommended_action=(
                "Iniciar reclamo comercial con PayPal/Wise por sobrecargo de tier"
                if fee_sev != SeverityLevel.INFO.value
                else "Comisiones dentro del contrato (<5.0%)"
            ),
        )
    )

    if any(r.severity == SeverityLevel.CRITICAL.value for r in rules):
        overall = OverallHealthStatus.FAILED.value
    elif any(r.severity == SeverityLevel.WARNING.value for r in rules):
        overall = OverallHealthStatus.WARNING.value
    else:
        overall = OverallHealthStatus.PASSED.value

    return GuardrailReport(
        evaluated_at=datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        overall_status=overall,
        total_records=total_records,
        stp_rate=round(stp_rate, 4),
        net_variance_usd=round(net_variance_usd, 2),
        abs_exposure_usd=round(abs_exposure_usd, 2),
        orphan_ledger_count=orphan_ledger_count,
        max_hourly_orphan_surge=max_hourly_orphan_surge,
        fee_drift_count=fee_drift_count,
        fee_drift_volume_share=round(fee_drift_share, 4),
        rules=rules,
    )
