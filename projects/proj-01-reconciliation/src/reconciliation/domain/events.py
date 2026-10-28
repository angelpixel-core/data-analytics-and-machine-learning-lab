"""Eventos de Dominio inmutables emitidos durante la conciliación y monitoreo SLA.

# INFO: [SHARED-CANDIDATE] `DomainEvent` constituye la clase base de eventos para todos
# los proyectos del laboratorio (`proj-01` a `proj-04`).
# TODO(shared-extraction): Mover `DomainEvent` a `shared/domain/events.py`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime


@dataclass(frozen=True, kw_only=True)
class DomainEvent:
    """Evento base inmutable con marca temporal UTC."""

    occurred_at: str = field(
        default_factory=lambda: datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    )


@dataclass(frozen=True, kw_only=True)
class ReconciliationCompletedEvent(DomainEvent):
    """Emitido cuando el motor de conciliación finaliza un lote de movimientos."""

    total_records: int
    exact_matches: int
    discrepancy_count: int
    ground_truth_accuracy_pct: float | None = None


@dataclass(frozen=True, kw_only=True)
class SLABreachDetectedEvent(DomainEvent):
    """Emitido cuando uno o más umbrales FinOps sufren degradación WARNING o CRITICAL."""

    overall_status: str
    violated_rule_ids: tuple[str, ...]
    net_variance_usd: float
    requires_immediate_paging: bool
