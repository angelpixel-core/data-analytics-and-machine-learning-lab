"""DTOs de respuesta serializables en JSON para los endpoints del Control Plane de FastAPI."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ReconciliationRunResponseDTO(BaseModel):
    """Respuesta estructurada tras la ejecución de una corrida batch de conciliación."""

    model_config = ConfigDict(frozen=True)

    run_id: str = Field(description="UUID único de la corrida para trazabilidad y auditoría")
    status: str = Field(description="Estado de la corrida (SUCCESS, WARNING, FAILED)")
    total_records: int = Field(description="Total de transacciones procesadas")
    stp_rate: float = Field(description="Tasa de procesamiento directo (STP)")
    net_variance_usd: float = Field(description="Varianza neta total acumulada en dólares")
    execution_time_ms: float = Field(description="Tiempo de ejecución en milisegundos")
    checksum_sha256: str = Field(description="Firma digital criptográfica SHA-256 de la corrida")
    storage_engine: str = Field(
        description="Motor de almacenamiento utilizado (POSTGRESQL o PARQUET_FALLBACK)"
    )
    timestamp: datetime = Field(description="Timestamp de finalización de la corrida")


class ReconciliationSummaryItemDTO(BaseModel):
    """Desglose por estado de auditoría contable."""

    model_config = ConfigDict(frozen=True)

    audit_status: str = Field(description="Estado de auditoría (ej. EXACT_MATCH, FX_SLIPPAGE)")
    total_transactions: int = Field(description="Cantidad de transacciones con este estado")
    share_pct: float = Field(description="Porcentaje respecto al total del lote")
    net_variance_usd: float = Field(description="Varianza neta total en USD")
    avg_lag_hours: float | None = Field(default=None, description="Retraso promedio en horas")


class ReconciliationSummaryResponseDTO(BaseModel):
    """Respuesta consolidada de resumen ejecutivo."""

    model_config = ConfigDict(frozen=True)

    total_records: int
    stp_rate: float
    items: list[ReconciliationSummaryItemDTO]


class TopVarianceItemDTO(BaseModel):
    """Fila de ranking de mayor desvío por divisa."""

    model_config = ConfigDict(frozen=True)

    rank: int = Field(description="Posición en el ranking por divisa")
    transaction_reference: str
    provider: str
    currency: str
    variance_usd: float
    audit_status: str


class FinOpsRuleEvaluationDTO(BaseModel):
    """Evaluación individual de una regla de SLA FinOps."""

    model_config = ConfigDict(frozen=True)

    rule_id: str
    rule_name: str
    passed: bool
    actual_value: float
    threshold_value: float
    unit: str
    delta_pct: float
    capital_at_risk_usd: float
    severity: str
    recommended_action: str


class FinOpsGuardrailsResponseDTO(BaseModel):
    """Respuesta de evaluación de SLAs y guardrails operativos."""

    model_config = ConfigDict(frozen=True)

    overall_status: str = Field(description="PASSED, WARNING, o FAILED")
    stp_rate: float
    total_records: int
    net_variance_usd: float
    orphan_count: int
    requires_immediate_paging: bool
    rules: list[FinOpsRuleEvaluationDTO]
