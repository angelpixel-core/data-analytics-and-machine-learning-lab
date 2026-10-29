"""Eventos de dominio emitidos por el motor de conciliación."""

from __future__ import annotations

from dataclasses import dataclass

from reconciliation.shared_kernel.domain.events import DomainEvent


@dataclass(frozen=True, kw_only=True)
class ReconciliationCompletedEvent(DomainEvent):
    """Emitido cuando el motor de conciliación finaliza un lote de movimientos."""

    total_records: int
    exact_matches: int
    discrepancy_count: int
    ground_truth_accuracy_pct: float | None = None
