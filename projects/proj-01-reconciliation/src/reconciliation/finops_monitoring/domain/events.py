"""Eventos de dominio emitidos durante la evaluación de guardrails FinOps."""

from __future__ import annotations

from dataclasses import dataclass

from reconciliation.shared_kernel.domain.events import DomainEvent


@dataclass(frozen=True, kw_only=True)
class SLABreachDetectedEvent(DomainEvent):
    """Emitido cuando uno o más umbrales FinOps sufren degradación WARNING o CRITICAL."""

    overall_status: str
    violated_rule_ids: tuple[str, ...]
    net_variance_usd: float
    requires_immediate_paging: bool
