"""Value Objects del subdominio de monitoreo FinOps y SLAs."""

from __future__ import annotations

from enum import StrEnum


class SeverityLevel(StrEnum):
    """Niveles de severidad para reglas de monitoreo FinOps SLA."""

    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class OverallHealthStatus(StrEnum):
    """Estado consolidado de salud operativa de un lote auditado."""

    PASSED = "PASSED"
    WARNING = "WARNING"
    FAILED = "FAILED"
