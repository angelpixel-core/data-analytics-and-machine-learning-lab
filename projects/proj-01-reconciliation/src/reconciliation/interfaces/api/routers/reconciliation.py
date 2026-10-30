"""Router de FastAPI para operaciones analíticas del motor de conciliación."""

from __future__ import annotations

import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query

from reconciliation.interfaces.api.dependencies import get_container, get_project_root
from reconciliation.interfaces.api.dtos import (
    ReconciliationRunResponseDTO,
    ReconciliationSummaryItemDTO,
    ReconciliationSummaryResponseDTO,
    TopVarianceItemDTO,
)
from reconciliation.interfaces.cli.container import ReconciliationContainer
from reconciliation.reconciliation_engine import (
    GetReconciliationSummaryQuery,
    GetTopVariancesByCurrencyQuery,
    PostgresAuditAdapter,
    RunReconciliationCommand,
)
from reconciliation.reconciliation_engine.application.ports.storage import AuditRunRecord

router = APIRouter(prefix="/reconciliation", tags=["Reconciliation Engine"])


@router.post(
    "/run",
    response_model=ReconciliationRunResponseDTO,
    summary="Disparar corrida batch de conciliación OLAP en DuckDB",
)
def run_reconciliation(
    container: ReconciliationContainer = Depends(get_container),
    project_root: Path = Depends(get_project_root),
) -> ReconciliationRunResponseDTO:
    """Ejecuta el pipeline sobre Parquet, firma la corrida con SHA-256 y persiste en auditoría."""
    start_time = time.perf_counter()
    run_id = str(uuid.uuid4())
    now = datetime.now()

    try:
        command = RunReconciliationCommand(base_dir=project_root)
        df = container.run_reconciliation_handler.handle(command)
        duration_ms = (time.perf_counter() - start_time) * 1000.0

        total = df.height
        exact_matches = df.filter(df["audit_status"] == "EXACT_MATCH").height
        stp_rate = round(exact_matches / total, 4) if total > 0 else 0.0
        net_variance = round(float(df["gross_variance"].sum()), 2)
        status = "SUCCESS" if stp_rate >= 0.70 else "WARNING"

        # Calcular conteos por estado contable
        status_counts = {
            s: int(df.filter(df["audit_status"] == s).height)
            for s in df["audit_status"].unique().to_list()
        }

        # Calcular firma digital criptográfica inmutable
        checksum = PostgresAuditAdapter.calculate_checksum(
            run_id=run_id,
            evaluated_at=now,
            total_records=total,
            net_variance_usd=net_variance,
            stp_rate=stp_rate,
        )

        # Persistir corrida en PostgreSQL (con fallback transparente a Parquet)
        audit_record = AuditRunRecord(
            run_id=run_id,
            evaluated_at=now,
            total_records=total,
            stp_rate=stp_rate,
            net_variance_usd=net_variance,
            status=status,
            status_counts=status_counts,
            checksum_sha256=checksum,
            storage_engine="",
        )
        persisted = container.audit_adapter.record_run(audit_record)

        return ReconciliationRunResponseDTO(
            run_id=run_id,
            status=status,
            total_records=total,
            stp_rate=stp_rate,
            net_variance_usd=net_variance,
            execution_time_ms=round(duration_ms, 2),
            checksum_sha256=persisted.checksum_sha256,
            storage_engine=persisted.storage_engine,
            timestamp=now,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Fallo en motor de conciliación: {exc}"
        ) from exc


@router.get(
    "/audit-runs",
    summary="Consultar trazabilidad histórica inmutable de corridas de auditoría",
)
def get_audit_runs(
    limit: int = Query(default=10, ge=1, le=100, description="Cantidad máxima de corridas"),
    container: ReconciliationContainer = Depends(get_container),
) -> list[dict[str, Any]]:
    """Devuelve las últimas corridas de auditoría con su firma SHA-256 y motor de persistencia."""
    runs = container.audit_adapter.get_latest_runs(limit=limit)
    return [
        {
            "run_id": r.run_id,
            "evaluated_at": r.evaluated_at.isoformat(),
            "total_records": r.total_records,
            "stp_rate": r.stp_rate,
            "net_variance_usd": r.net_variance_usd,
            "status": r.status,
            "status_counts": r.status_counts,
            "checksum_sha256": r.checksum_sha256,
            "storage_engine": r.storage_engine,
        }
        for r in runs
    ]


@router.get(
    "/summary",
    response_model=ReconciliationSummaryResponseDTO,
    summary="Consultar resumen ejecutivo de conciliación por estado contable",
)
def get_summary(
    container: ReconciliationContainer = Depends(get_container),
    project_root: Path = Depends(get_project_root),
) -> ReconciliationSummaryResponseDTO:
    """Retorna métricas agregadas por cada uno de los 7 estados canónicos de auditoría."""
    parquet_path = project_root / "data" / "processed" / "reconciled_movements.parquet"
    if not parquet_path.exists():
        raise HTTPException(
            status_code=404,
            detail="reconciled_movements.parquet no existe. Ejecuta POST /run primero.",
        )

    try:
        query = GetReconciliationSummaryQuery(parquet_path=parquet_path)
        rows = container.summary_query_handler.handle(query)

        total_records = sum(int(r["total_transacciones"]) for r in rows)
        exact_count = next(
            (int(r["total_transacciones"]) for r in rows if r["audit_status"] == "EXACT_MATCH"),
            0,
        )
        stp_rate = round(exact_count / total_records, 4) if total_records > 0 else 0.0

        items = [
            ReconciliationSummaryItemDTO(
                audit_status=r["audit_status"],
                total_transactions=int(r["total_transacciones"]),
                share_pct=round((int(r["total_transacciones"]) / total_records) * 100.0, 2),
                net_variance_usd=float(r["varianza_neta_usd"]),
                avg_lag_hours=(
                    float(r["lag_promedio_horas"]) if r["lag_promedio_horas"] is not None else None
                ),
            )
            for r in rows
        ]

        return ReconciliationSummaryResponseDTO(
            total_records=total_records,
            stp_rate=stp_rate,
            items=items,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error consultando resumen: {exc}") from exc


@router.get(
    "/rankings",
    response_model=list[TopVarianceItemDTO],
    summary="Consultar mayores desvíos por divisa mediante Window Functions",
)
def get_rankings(
    top_n: int = Query(default=2, ge=1, le=10, description="Top N por divisa"),
    limit: int = Query(default=8, ge=1, le=50, description="Límite total de filas"),
    container: ReconciliationContainer = Depends(get_container),
    project_root: Path = Depends(get_project_root),
) -> list[TopVarianceItemDTO]:
    """Retorna las transacciones con mayores varianzas utilizando Window Functions OLAP."""
    parquet_path = project_root / "data" / "processed" / "reconciled_movements.parquet"
    if not parquet_path.exists():
        raise HTTPException(
            status_code=404,
            detail="reconciled_movements.parquet no existe. Ejecuta POST /run primero.",
        )

    try:
        query = GetTopVariancesByCurrencyQuery(parquet_path=parquet_path, top_n=top_n, limit=limit)
        rows = container.ranking_query_handler.handle(query)

        return [
            TopVarianceItemDTO(
                rank=int(r["variance_rank_in_currency"]),
                transaction_reference=r["transaction_reference"],
                provider=r["provider"],
                currency=r["currency"],
                variance_usd=float(r["variance_usd"]),
                audit_status=r["audit_status"],
            )
            for r in rows
        ]
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error consultando rankings: {exc}") from exc
