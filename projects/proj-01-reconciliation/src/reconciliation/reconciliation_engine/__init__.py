"""Componente Vertical: Motor de Conciliación Financiera (reconciliation_engine)."""

from reconciliation.reconciliation_engine.application import (
    GenerateSyntheticDataCommand,
    GenerateSyntheticDataHandler,
    GetReconciliationSummaryHandler,
    GetReconciliationSummaryQuery,
    GetTopVariancesByCurrencyHandler,
    GetTopVariancesByCurrencyQuery,
    RunReconciliationCommand,
    RunReconciliationHandler,
)
from reconciliation.reconciliation_engine.domain import (
    ACTION_MAPPINGS,
    LedgerEntry,
    PayPalStatementRow,
    ReconciliationCompletedEvent,
    ReconciliationGroundTruth,
    ReconciliationMatch,
    WiseStatementRow,
    classify_audit_movement,
)
from reconciliation.reconciliation_engine.infrastructure import (
    DuckDBAdapter,
    ParquetStorageAdapter,
    PostgresAuditAdapter,
    SyntheticDataGeneratorAdapter,
)

__all__ = [
    "ACTION_MAPPINGS",
    "DuckDBAdapter",
    "GenerateSyntheticDataCommand",
    "GenerateSyntheticDataHandler",
    "GetReconciliationSummaryHandler",
    "GetReconciliationSummaryQuery",
    "GetTopVariancesByCurrencyHandler",
    "GetTopVariancesByCurrencyQuery",
    "LedgerEntry",
    "PayPalStatementRow",
    "ParquetStorageAdapter",
    "PostgresAuditAdapter",
    "ReconciliationCompletedEvent",
    "ReconciliationGroundTruth",
    "ReconciliationMatch",
    "RunReconciliationCommand",
    "RunReconciliationHandler",
    "SyntheticDataGeneratorAdapter",
    "WiseStatementRow",
    "classify_audit_movement",
]
