"""Entidades y agregados para el monitoreo de SLAs y guardrails FinOps."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from reconciliation.finops_monitoring.domain.value_objects import (
    OverallHealthStatus,
    SeverityLevel,
)


@dataclass(slots=True)
class AlertChannelsConfig:
    """Configuración de canales destino para despacho de alertas FinOps."""

    slack_channel: str = "#finops-reconciliation-alerts"
    teams_channel: str = "FinOps & Treasury Guardrails"
    whatsapp_template: str = "finops_sla_breach_alert_v1"
    dlq_ticket_queue: str = "FINOPS-DLQ"

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> AlertChannelsConfig:
        if not data:
            return cls()
        return cls(
            slack_channel=str(data.get("slack_channel", "#finops-reconciliation-alerts")),
            teams_channel=str(data.get("teams_channel", "FinOps & Treasury Guardrails")),
            whatsapp_template=str(data.get("whatsapp_template", "finops_sla_breach_alert_v1")),
            dlq_ticket_queue=str(data.get("dlq_ticket_queue", "FINOPS-DLQ")),
        )


@dataclass(slots=True)
class FinOpsThresholds:
    """Contrato de umbrales matemáticos para los 4 SLA Gates de conciliación."""

    version: str = "1.0.0"
    domain: str = "fintech-reconciliation-proj-01"
    min_stp_rate: float = 0.80
    critical_stp_rate: float = 0.50
    max_net_variance_usd: float = 10000.0
    critical_net_variance_usd: float = 50000.0
    max_orphan_count: int = 5
    critical_orphan_count: int = 100
    max_hourly_orphan_surge: int = 3
    max_fee_drift_percentage: float = 0.05
    max_fee_drift_volume_share: float = 0.02
    critical_fee_drift_volume_share: float = 0.20
    alert_channels: AlertChannelsConfig = field(default_factory=AlertChannelsConfig)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> FinOpsThresholds:
        """Construye la entidad desde un diccionario JSON validando tipos básicos."""
        channels_raw = raw.get("alert_channels")
        return cls(
            version=str(raw.get("version", "1.0.0")),
            domain=str(raw.get("domain", "fintech-reconciliation-proj-01")),
            min_stp_rate=float(raw.get("min_stp_rate", 0.80)),
            critical_stp_rate=float(raw.get("critical_stp_rate", 0.50)),
            max_net_variance_usd=float(raw.get("max_net_variance_usd", 10000.0)),
            critical_net_variance_usd=float(raw.get("critical_net_variance_usd", 50000.0)),
            max_orphan_count=int(raw.get("max_orphan_count", 5)),
            critical_orphan_count=int(raw.get("critical_orphan_count", 100)),
            max_hourly_orphan_surge=int(raw.get("max_hourly_orphan_surge", 3)),
            max_fee_drift_percentage=float(raw.get("max_fee_drift_percentage", 0.05)),
            max_fee_drift_volume_share=float(raw.get("max_fee_drift_volume_share", 0.02)),
            critical_fee_drift_volume_share=float(raw.get("critical_fee_drift_volume_share", 0.20)),
            alert_channels=AlertChannelsConfig.from_dict(
                channels_raw if isinstance(channels_raw, dict) else None
            ),
        )

    @classmethod
    def from_json_file(cls, config_path: Path | None = None) -> FinOpsThresholds:
        """Carga los umbrales FinOps desde un JSON o retorna la configuración por defecto."""
        if config_path is not None and config_path.exists():
            raw_data = json.loads(config_path.read_text(encoding="utf-8"))
            return cls.from_dict(raw_data)
        return cls()


@dataclass(slots=True)
class RuleEvaluation:
    """Resultado individual de la evaluación de una regla FinOps SLA."""

    rule_id: str
    rule_name: str
    actual_value: float
    threshold_value: float
    unit: str
    delta_pct: float
    capital_at_risk_usd: float
    severity: SeverityLevel | str
    passed: bool
    recommended_action: str


@dataclass(slots=True)
class GuardrailReport:
    """Agregado de salud financiera y evaluación consolidada de guardrails."""

    evaluated_at: str
    overall_status: OverallHealthStatus | str
    total_records: int
    stp_rate: float
    net_variance_usd: float
    abs_exposure_usd: float
    orphan_ledger_count: int
    max_hourly_orphan_surge: int
    fee_drift_count: int
    fee_drift_volume_share: float
    rules: list[RuleEvaluation]

    def to_dict(self) -> dict[str, Any]:
        """Serializa el agregado de dominio a un diccionario primitivo."""
        data = asdict(self)
        data["overall_status"] = str(self.overall_status)
        for rule in data["rules"]:
            rule["severity"] = str(rule["severity"])
        return data
