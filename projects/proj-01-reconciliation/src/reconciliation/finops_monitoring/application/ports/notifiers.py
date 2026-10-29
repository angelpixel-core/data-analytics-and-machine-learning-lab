"""Puertos de notificación de incidentes FinOps (Webhooks y Consola)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol

from reconciliation.finops_monitoring.domain.entities import (
    FinOpsThresholds,
    GuardrailReport,
)


class AlertNotifierPort(Protocol):
    """Puerto para despacho de alertas y reportes de umbrales FinOps."""

    def notify(
        self,
        report: GuardrailReport,
        thresholds: FinOpsThresholds | None = None,
        output_path: Path | None = None,
    ) -> dict[str, Any]:
        """Despacha o renderiza la alerta de salud financiera y retorna el payload emitido."""
        ...
