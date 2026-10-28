"""Adaptador de salida en consola interactiva usando `Rich`.

# INFO: [SHARED-CANDIDATE] El renderizador semafórico Rich es reutilizable en
# todos los proyectos del monorepo (`proj-01` a `proj-04`).
# TODO(shared-extraction): Promover `RichConsoleAdapter` a `shared/infrastructure/notifications/`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from reconciliation.domain.entities import FinOpsThresholds, GuardrailReport


class RichConsoleAdapter:
    """Implementa `AlertNotifierPort` imprimiendo reportes ejecutivos en la terminal."""

    def __init__(self, console: Console | None = None) -> None:
        self._console = console

    def render_report(self, report: GuardrailReport) -> None:
        """Imprime en la consola Rich el banner semafórico y la tabla de SLA Gates."""
        out = self._console or Console()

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
        title_style, border_style, banner_title = status_styles[str(report.overall_status)]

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
                sev_badge[str(r.severity)],
                r.recommended_action,
            )

        out.print(table)
        out.print()

    def notify(
        self,
        report: GuardrailReport,
        thresholds: FinOpsThresholds | None = None,
        output_path: Path | None = None,
    ) -> dict[str, Any]:
        """Renderiza el reporte en terminal Rich y retorna el resumen."""
        self.render_report(report=report)
        return report.to_dict()
