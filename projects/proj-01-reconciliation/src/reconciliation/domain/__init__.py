"""Capa Domain (Anillo Interno): Value Objects, Entidades, Eventos y Servicios de Dominio.

Esta capa carece por completo de dependencias hacia frameworks o librerías externas
(sin DuckDB, Polars, OpenPyXL, Pydantic ni Rich).
"""

from reconciliation.domain.entities import (
    AlertChannelsConfig,
    FinOpsThresholds,
    GuardrailReport,
    LedgerEntry,
    PayPalStatementRow,
    ReconciliationGroundTruth,
    ReconciliationMatch,
    RuleEvaluation,
    WiseStatementRow,
)
from reconciliation.domain.events import (
    DomainEvent,
    ReconciliationCompletedEvent,
    SLABreachDetectedEvent,
)
from reconciliation.domain.services import (
    ACTION_MAPPINGS,
    classify_audit_movement,
    evaluate_sla_rules,
)
from reconciliation.domain.value_objects import (
    AuditStatus,
    Currency,
    Money,
    OverallHealthStatus,
    PaymentDirection,
    ProviderName,
    SeverityLevel,
)

__all__ = [
    "ACTION_MAPPINGS",
    "AlertChannelsConfig",
    "AuditStatus",
    "Currency",
    "DomainEvent",
    "FinOpsThresholds",
    "GuardrailReport",
    "LedgerEntry",
    "Money",
    "OverallHealthStatus",
    "PayPalStatementRow",
    "PaymentDirection",
    "ProviderName",
    "ReconciliationCompletedEvent",
    "ReconciliationGroundTruth",
    "ReconciliationMatch",
    "RuleEvaluation",
    "SLABreachDetectedEvent",
    "SeverityLevel",
    "WiseStatementRow",
    "classify_audit_movement",
    "evaluate_sla_rules",
]
