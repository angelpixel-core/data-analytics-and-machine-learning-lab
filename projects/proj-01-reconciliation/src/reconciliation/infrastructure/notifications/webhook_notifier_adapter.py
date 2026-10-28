"""Adaptador de Webhooks multi-canal (Slack Block Kit, Teams Adaptive Cards y WhatsApp Cloud API).

# INFO: [SHARED-CANDIDATE] Este despachador multi-canal es directamente reutilizable
# para alertas de anomalías de trading (`proj-02`) y mensajería BI en WhatsApp (`proj-04`).
# TODO(shared-extraction): Extraer `MultiChannelWebhookAdapter` a `shared/infrastructure/`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from reconciliation.domain.entities import FinOpsThresholds, GuardrailReport


class MultiChannelWebhookAdapter:
    """Implementa `AlertNotifierPort` generando y persistiendo payloads multi-canal."""

    def build_payload(
        self,
        report: GuardrailReport,
        thresholds: FinOpsThresholds | None = None,
    ) -> dict[str, Any]:
        """Construye un payload multi-canal compatible con Slack, Teams y WhatsApp Cloud API."""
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
                    f"`{report.orphan_ledger_count}` orphans | "
                    f"`{report.fee_drift_count}` fee drifts"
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

        dlq_url = f"https://angelsolutions.com/finops/dlq/{cfg.alert_channels.dlq_ticket_queue}"
        excel_url = "https://angelsolutions.com/portfolio/proj-01-reconciliation/excel-model"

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
                            "url": excel_url,
                            "action_id": "open_excel_audit_model",
                        },
                        {
                            "type": "button",
                            "text": {"type": "plain_text", "text": "🎫 Abrir Ticket DLQ"},
                            "style": "danger" if is_critical else "default",
                            "url": dlq_url,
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
                                "url": excel_url,
                            },
                            {
                                "type": "Action.OpenUrl",
                                "title": "Abrir Ticket DLQ",
                                "url": dlq_url,
                            },
                        ],
                    },
                }
            ],
        }

        whatsapp_cloud_template = {
            "messaging_product": "whatsapp",
            "type": "template",
            "template": {
                "name": cfg.alert_channels.whatsapp_template,
                "language": {"code": "es"},
                "components": [
                    {
                        "type": "body",
                        "parameters": [
                            {"type": "text", "text": str(report.overall_status)},
                            {"type": "text", "text": f"{report.stp_rate * 100:.2f}%"},
                            {"type": "text", "text": f"${report.net_variance_usd:,.2f} USD"},
                            {"type": "text", "text": str(len(violated_rules))},
                        ],
                    }
                ],
            },
        }

        return {
            "metadata": {
                "domain": cfg.domain,
                "thresholds_version": cfg.version,
                "evaluated_at": report.evaluated_at,
                "overall_status": report.overall_status,
                "requires_immediate_paging": is_critical,
            },
            "summary": report.to_dict(),
            "slack_block_kit": slack_block_kit,
            "teams_adaptive_card": teams_adaptive_card,
            "whatsapp_cloud_template": whatsapp_cloud_template,
        }

    def notify(
        self,
        report: GuardrailReport,
        thresholds: FinOpsThresholds | None = None,
        output_path: Path | None = None,
    ) -> dict[str, Any]:
        """Construye el payload JSON y lo escribe en disco si se provee `output_path`."""
        payload = self.build_payload(report=report, thresholds=thresholds)
        if output_path is not None:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(
                json.dumps(payload, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        return payload
