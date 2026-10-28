"""Motor de Monitoreo FinOps y Despachador de Alertas de Umbrales (SLA Guardrails).

Evalúa la calidad operativa y financiera del dataset conciliado frente a umbrales
contractuales (STP Rate, Exposición Neta, Ráfaga de Huérfanos y Fee Drift),
emitiendo alertas visuales en terminal (Rich) y payloads estructurados para
Slack Block Kit y Microsoft Teams Adaptive Cards.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

import duckdb
import polars as pl
from pydantic import BaseModel, Field
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

SeverityLevel = Literal["INFO", "WARNING", "CRITICAL"]
OverallHealthStatus = Literal["PASSED", "WARNING", "FAILED"]


class AlertChannelsConfig(BaseModel):
    """Configuración de canales destino para despacho de alertas FinOps."""

    slack_channel: str = "#finops-reconciliation-alerts"
    teams_channel: str = "FinOps & Treasury Guardrails"
    dlq_ticket_queue: str = "FINOPS-DLQ"


class FinOpsThresholds(BaseModel):
    """Contrato de umbrales matemáticos para los SLA Gates de conciliación."""

    version: str = "1.0.0"
    domain: str = "fintech-reconciliation-proj-01"
    min_stp_rate: float = Field(default=0.80, ge=0.0, le=1.0)
    critical_stp_rate: float = Field(default=0.50, ge=0.0, le=1.0)
    max_net_variance_usd: float = Field(default=10000.0, ge=0.0)
    critical_net_variance_usd: float = Field(default=50000.0, ge=0.0)
    max_orphan_count: int = Field(default=5, ge=0)
    critical_orphan_count: int = Field(default=100, ge=0)
    max_hourly_orphan_surge: int = Field(default=3, ge=1)
    max_fee_drift_percentage: float = Field(default=0.05, ge=0.0, le=1.0)
    max_fee_drift_volume_share: float = Field(default=0.02, ge=0.0, le=1.0)
    critical_fee_drift_volume_share: float = Field(default=0.20, ge=0.0, le=1.0)
    alert_channels: AlertChannelsConfig = Field(default_factory=AlertChannelsConfig)


class RuleEvaluation(BaseModel):
    """Resultado individual de la evaluación de una regla FinOps."""

    rule_id: str
    rule_name: str
    actual_value: float
    threshold_value: float
    unit: str
    delta_pct: float
    capital_at_risk_usd: float
    severity: SeverityLevel
    passed: bool
    recommended_action: str


class GuardrailReport(BaseModel):
    """Reporte consolidado de salud financiera y evaluación de guardrails."""

    evaluated_at: str
    overall_status: OverallHealthStatus
    total_records: int
    stp_rate: float
    net_variance_usd: float
    abs_exposure_usd: float
    orphan_ledger_count: int
    max_hourly_orphan_surge: int
    fee_drift_count: int
    fee_drift_volume_share: float
    rules: list[RuleEvaluation]


def load_thresholds(config_path: Path | None = None) -> FinOpsThresholds:
    """Carga los umbrales FinOps desde archivo JSON o retorna los valores por defecto."""
    if config_path is not None and config_path.exists():
        raw_data = json.loads(config_path.read_text(encoding="utf-8"))
        return FinOpsThresholds.model_validate(raw_data)
    return FinOpsThresholds()


def evaluate_reconciliation_dataframe(
    df: pl.DataFrame,
    thresholds: FinOpsThresholds | None = None,
) -> GuardrailReport:
    """Evalúa los 4 SLA Gates financieros sobre un DataFrame conciliado usando DuckDB."""
    cfg = thresholds or FinOpsThresholds()

    conn = duckdb.connect(database=":memory:")
    conn.register("reconciled_view", df)

    kpi_row = conn.execute(
        """
        SELECT
            COUNT(*) AS total_records,
            SUM(CASE WHEN audit_status = 'EXACT_MATCH' THEN 1 ELSE 0 END) AS exact_matches,
            COALESCE(SUM(gross_variance_cents) / 100.0, 0.0) AS net_variance_usd,
            COALESCE(SUM(ABS(gross_variance_cents)) / 100.0, 0.0) AS abs_exposure_usd,
            SUM(CASE WHEN audit_status = 'ORPHAN_LEDGER' THEN 1 ELSE 0 END) AS orphan_ledger_count,
            COALESCE(
                SUM(
                    CASE WHEN audit_status = 'ORPHAN_LEDGER'
                    THEN ABS(gross_variance_cents) ELSE 0 END
                ) / 100.0,
                0.0
            ) AS orphan_exposure_usd,
            SUM(CASE WHEN audit_status = 'FEE_DRIFT' THEN 1 ELSE 0 END) AS fee_drift_count,
            COALESCE(
                SUM(
                    CASE WHEN audit_status = 'FEE_DRIFT'
                    THEN ABS(provider_fee_cents) ELSE 0 END
                ) / 100.0,
                0.0
            ) AS fee_drift_exposure_usd
        FROM reconciled_view
        """
    ).fetchone()

    assert kpi_row is not None
    total_records = int(kpi_row[0] or 0)
    exact_matches = int(kpi_row[1] or 0)
    net_variance_usd = float(kpi_row[2] or 0.0)
    abs_exposure_usd = float(kpi_row[3] or 0.0)
    orphan_ledger_count = int(kpi_row[4] or 0)
    orphan_exposure_usd = float(kpi_row[5] or 0.0)
    fee_drift_count = int(kpi_row[6] or 0)
    fee_drift_exposure_usd = float(kpi_row[7] or 0.0)

    stp_rate = (exact_matches / total_records) if total_records > 0 else 1.0
    fee_drift_share = (fee_drift_count / total_records) if total_records > 0 else 0.0

    # Ventana horaria de eventos ORPHAN_LEDGER (Orphan Surge)
    surge_row = conn.execute(
        """
        SELECT COALESCE(MAX(hourly_cnt), 0)
        FROM (
            SELECT
                DATE_TRUNC('hour', TRY_CAST(ledger_timestamp AS TIMESTAMP)) AS hr_bucket,
                COUNT(*) AS hourly_cnt
            FROM reconciled_view
            WHERE audit_status = 'ORPHAN_LEDGER'
              AND ledger_timestamp IS NOT NULL
            GROUP BY 1
        )
        """
    ).fetchone()
    max_hourly_orphan_surge = int(surge_row[0] or 0) if surge_row else 0

    rules: list[RuleEvaluation] = []

    # Regla 1: Tasa STP Crítica
    stp_delta_pct = (
        ((stp_rate - cfg.min_stp_rate) / cfg.min_stp_rate) * 100.0 if cfg.min_stp_rate > 0 else 0.0
    )
    if stp_rate < cfg.critical_stp_rate:
        stp_sev: SeverityLevel = "CRITICAL"
    elif stp_rate < cfg.min_stp_rate:
        stp_sev = "WARNING"
    else:
        stp_sev = "INFO"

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
            passed=stp_sev == "INFO",
            recommended_action=(
                "Auditar reglas de normalización y desvíos FX/Fee en pasarelas"
                if stp_sev != "INFO"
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
        var_sev: SeverityLevel = "CRITICAL"
    elif abs_net_var > cfg.max_net_variance_usd:
        var_sev = "WARNING"
    else:
        var_sev = "INFO"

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
            passed=var_sev == "INFO",
            recommended_action=(
                "Escalar a Tesorería y congelar liquidación de lotes con FX_SLIPPAGE"
                if var_sev != "INFO"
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
        orph_sev: SeverityLevel = "CRITICAL"
    elif (
        orphan_ledger_count > cfg.max_orphan_count
        or max_hourly_orphan_surge >= cfg.max_hourly_orphan_surge
    ):
        orph_sev = "WARNING"
    else:
        orph_sev = "INFO"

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
            passed=orph_sev == "INFO",
            recommended_action=(
                f"Inspeccionar Dead-Letter Queue (DLQ); pico horario={max_hourly_orphan_surge}h"
                if orph_sev != "INFO"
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
        fee_sev: SeverityLevel = "CRITICAL"
    elif fee_drift_share > cfg.max_fee_drift_volume_share:
        fee_sev = "WARNING"
    else:
        fee_sev = "INFO"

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
            passed=fee_sev == "INFO",
            recommended_action=(
                "Iniciar reclamo comercial con PayPal/Wise por sobrecargo de tier"
                if fee_sev != "INFO"
                else "Comisiones dentro del contrato (<5.0%)"
            ),
        )
    )

    if any(r.severity == "CRITICAL" for r in rules):
        overall: OverallHealthStatus = "FAILED"
    elif any(r.severity == "WARNING" for r in rules):
        overall = "WARNING"
    else:
        overall = "PASSED"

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


def build_alert_webhook_payload(
    report: GuardrailReport,
    thresholds: FinOpsThresholds | None = None,
) -> dict[str, object]:
    """Construye un payload multi-canal compatible con Slack Block Kit y Teams Adaptive Cards."""
    cfg = thresholds or FinOpsThresholds()
    is_critical = report.overall_status == "FAILED"
    mention_prefix = (
        "<!channel> 🚨 *CRITICAL FINOPS INCIDENT*"
        if is_critical
        else (
            "⚠️ *FINOPS SLA WARNING*"
            if report.overall_status == "WARNING"
            else "✅ *FINOPS SLA HEALTHY*"
        )
    )

    violated_rules = [r for r in report.rules if not r.passed]
    fields_slack = [
        {
            "type": "mrkdwn",
            "text": f"*Overall Status:*\n`{report.overall_status}`",
        },
        {
            "type": "mrkdwn",
            "text": (
                f"*STP Rate:*\n`{report.stp_rate * 100:.2f}%` "
                f"(SLA >= {cfg.min_stp_rate * 100:.1f}%)"
            ),
        },
        {
            "type": "mrkdwn",
            "text": f"*Net Variance:*\n`${report.net_variance_usd:,.2f} USD`",
        },
        {
            "type": "mrkdwn",
            "text": (
                f"*Orphan Ledger / Fee Drift:*\n"
                f"`{report.orphan_ledger_count}` orphans | `{report.fee_drift_count}` fee drifts"
            ),
        },
    ]

    violation_lines = [
        f"• *[{r.severity}] {r.rule_id}* ({r.rule_name}): "
        f"actual `{r.actual_value}{r.unit}` vs SLA `{r.threshold_value}{r.unit}` "
        f"(Delta: `{r.delta_pct:+.1f}%` | Riesgo: `${r.capital_at_risk_usd:,.2f}`) "
        f"→ _{r.recommended_action}_"
        for r in violated_rules
    ] or ["• Todos los indicadores cumplen con los umbrales contractuales."]

    slack_block_kit = {
        "channel": cfg.alert_channels.slack_channel,
        "text": f"{mention_prefix} — Reconciliation Guardrails ({report.overall_status})",
        "blocks": [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"FinOps Guardrail Report: {report.overall_status}",
                },
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": (
                        f"{mention_prefix}\nEvaluación ejecutada el `{report.evaluated_at}` "
                        f"sobre `{report.total_records}` movimientos."
                    ),
                },
            },
            {
                "type": "section",
                "fields": fields_slack,
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "*Detalle de Reglas Evaluadas:*\n" + "\n".join(violation_lines),
                },
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "📊 Ver en Excel Audit Model"},
                        "style": "primary",
                        "url": "https://angelsolutions.com/portfolio/proj-01-reconciliation/excel-model",
                        "action_id": "open_excel_audit_model",
                    },
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "🎫 Abrir Ticket DLQ"},
                        "style": "danger" if is_critical else "default",
                        "url": f"https://angelsolutions.com/finops/dlq/{cfg.alert_channels.dlq_ticket_queue}",
                        "action_id": "open_dlq_ticket",
                    },
                ],
            },
        ],
    }

    teams_adaptive_card = {
        "type": "message",
        "attachments": [
            {
                "contentType": "application/vnd.microsoft.card.adaptive",
                "content": {
                    "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
                    "type": "AdaptiveCard",
                    "version": "1.4",
                    "body": [
                        {
                            "type": "TextBlock",
                            "size": "Large",
                            "weight": "Bolder",
                            "color": "Attention"
                            if is_critical
                            else ("Warning" if report.overall_status == "WARNING" else "Good"),
                            "text": f"FinOps Guardrails — Status: {report.overall_status}",
                        },
                        {
                            "type": "FactSet",
                            "facts": [
                                {"title": "Evaluated At", "value": report.evaluated_at},
                                {"title": "Total Records", "value": str(report.total_records)},
                                {"title": "STP Rate", "value": f"{report.stp_rate * 100:.2f}%"},
                                {
                                    "title": "Net Variance (USD)",
                                    "value": f"${report.net_variance_usd:,.2f}",
                                },
                                {
                                    "title": "Orphan Ledger Count",
                                    "value": str(report.orphan_ledger_count),
                                },
                                {
                                    "title": "Fee Drift Share",
                                    "value": f"{report.fee_drift_volume_share * 100:.2f}%",
                                },
                            ],
                        },
                    ],
                    "actions": [
                        {
                            "type": "Action.OpenUrl",
                            "title": "Ver en Excel",
                            "url": "https://angelsolutions.com/portfolio/proj-01-reconciliation/excel-model",
                        },
                        {
                            "type": "Action.OpenUrl",
                            "title": "Abrir Ticket DLQ",
                            "url": f"https://angelsolutions.com/finops/dlq/{cfg.alert_channels.dlq_ticket_queue}",
                        },
                    ],
                },
            }
        ],
    }

    return {
        "metadata": {
            "domain": cfg.domain,
            "thresholds_version": cfg.version,
            "evaluated_at": report.evaluated_at,
            "overall_status": report.overall_status,
            "requires_immediate_paging": is_critical,
        },
        "summary": report.model_dump(),
        "slack_block_kit": slack_block_kit,
        "teams_adaptive_card": teams_adaptive_card,
    }


def render_rich_guardrail_report(
    report: GuardrailReport,
    console: Console | None = None,
) -> None:
    """Imprime en la consola Rich el banner semafórico de incidente y la tabla de SLA Gates."""
    out = console or Console()

    status_styles = {
        "PASSED": ("bold green", "green", "✅ FINOPS GUARDRAILS PASSED — ALL SLAS HEALTHY"),
        "WARNING": (
            "bold yellow",
            "yellow",
            "⚠️  FINOPS SLA WARNING — DEGRADATION DETECTED (AUDIT REQUIRED)",
        ),
        "CRITICAL": (
            "bold white on red",
            "red",
            "🚨 CRITICAL FINOPS INCIDENT — SLA BREACH DETECTED",
        ),
        "FAILED": (
            "bold white on red",
            "red",
            "🚨 CRITICAL FINOPS INCIDENT — SLA BREACH DETECTED (@channel)",
        ),
    }
    title_style, border_style, banner_title = status_styles[report.overall_status]

    summary_text = Text()
    summary_text.append(f"{banner_title}\n", style=title_style)
    summary_text.append(
        f"Evaluado: {report.evaluated_at}  |  Registros: {report.total_records:,}  |  "
        f"STP Rate: {report.stp_rate * 100:.2f}%  |  "
        f"Varianza Neta: ${report.net_variance_usd:,.2f} USD  |  "
        f"Exposición Bruta: ${report.abs_exposure_usd:,.2f} USD",
        style="bold white",
    )

    out.print()
    out.print(
        Panel(
            summary_text,
            title="[bold]FinOps Threshold Monitoring & Alert Dispatcher[/bold]",
            border_style=border_style,
            expand=True,
        )
    )

    table = Table(
        title="Evaluación de Umbrales Financieros (SLA Gates)",
        show_header=True,
        header_style="bold cyan",
        expand=True,
    )
    table.add_column("Regla / SLA Gate", style="bold")
    table.add_column("Valor Real", justify="right")
    table.add_column("Umbral SLA", justify="right")
    table.add_column("Delta (%)", justify="right")
    table.add_column("Capital en Riesgo", justify="right")
    table.add_column("Severidad", justify="center")
    table.add_column("Acción Operativa Recomendada")

    sev_badge = {
        "INFO": "[bold green]INFO (OK)[/bold green]",
        "WARNING": "[bold yellow]WARNING[/bold yellow]",
        "CRITICAL": "[bold white on red]CRITICAL[/bold white on red]",
    }

    for r in report.rules:
        table.add_row(
            f"{r.rule_id}\n[dim]{r.rule_name}[/dim]",
            f"{r.actual_value:,.2f} {r.unit}",
            f"{r.threshold_value:,.2f} {r.unit}",
            f"{r.delta_pct:+.1f}%",
            f"${r.capital_at_risk_usd:,.2f}",
            sev_badge[r.severity],
            r.recommended_action,
        )

    out.print(table)
    out.print()


def run_finops_guardrails(
    base_dir: Path,
    config_path: Path | None = None,
    fail_on_warning: bool = False,
) -> tuple[GuardrailReport, Path, int]:
    """Ejecuta el pipeline completo de monitoreo FinOps sobre reconciled_movements.parquet."""
    parquet_path = base_dir / "data/processed/reconciled_movements.parquet"
    default_cfg_path = config_path or (base_dir / "config/finops_thresholds.json")
    payload_out_path = base_dir / "data/processed/latest_alert_payload.json"

    if not parquet_path.exists():
        from run_sql_reconciliation import run_reconciliation

        run_reconciliation(base_dir)

    df = pl.read_parquet(parquet_path)
    thresholds = load_thresholds(default_cfg_path)
    report = evaluate_reconciliation_dataframe(df, thresholds=thresholds)
    payload = build_alert_webhook_payload(report, thresholds=thresholds)

    payload_out_path.parent.mkdir(parents=True, exist_ok=True)
    payload_out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    render_rich_guardrail_report(report)
    print(f"Payload de alerta exportado exitosamente en: {payload_out_path}")

    exit_code = 0
    if report.overall_status == "FAILED":
        exit_code = 1
    elif fail_on_warning and report.overall_status == "WARNING":
        exit_code = 1

    return report, payload_out_path, exit_code


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Ejecuta el motor de monitoreo FinOps y despachador de alertas de umbrales."
    )
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path("projects/proj-01-reconciliation"),
        help="Directorio raíz del Proyecto 01.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Ruta opcional al archivo JSON de umbrales FinOps.",
    )
    parser.add_argument(
        "--fail-on-warning",
        action="store_true",
        help="Retorna exit code 1 también ante alertas de severidad WARNING.",
    )
    args = parser.parse_args()

    _, _, code = run_finops_guardrails(
        base_dir=args.base_dir,
        config_path=args.config,
        fail_on_warning=args.fail_on_warning,
    )
    return code


if __name__ == "__main__":
    sys.exit(main())
