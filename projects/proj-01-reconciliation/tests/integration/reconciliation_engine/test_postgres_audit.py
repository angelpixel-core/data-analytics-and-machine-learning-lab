"""Pruebas de integración para PostgresAuditAdapter con fallback Parquet y firma SHA256."""

from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import polars as pl
from reconciliation.reconciliation_engine.application.ports.storage import AuditRunRecord
from reconciliation.reconciliation_engine.infrastructure.persistence.postgres_audit_adapter import (
    PostgresAuditAdapter,
)


def test_calculate_checksum_deterministic():
    """El cálculo del checksum SHA256 debe ser determinista e inmutable."""
    now = datetime(2026, 10, 30, 12, 0, 0, tzinfo=UTC)
    run_id = "00000000-0000-0000-0000-000000000001"

    hash1 = PostgresAuditAdapter.calculate_checksum(
        run_id=run_id,
        evaluated_at=now,
        total_records=150,
        net_variance_usd=-45.20,
        stp_rate=0.9250,
    )
    hash2 = PostgresAuditAdapter.calculate_checksum(
        run_id=run_id,
        evaluated_at=now,
        total_records=150,
        net_variance_usd=-45.20,
        stp_rate=0.9250,
    )
    assert hash1 == hash2
    assert len(hash1) == 64  # SHA256 hex string


def test_calculate_checksum_sensitivity():
    """Cualquier alteración en el valor debe cambiar el checksum SHA256."""
    now = datetime(2026, 10, 30, 12, 0, 0, tzinfo=UTC)
    run_id = "00000000-0000-0000-0000-000000000001"

    original = PostgresAuditAdapter.calculate_checksum(
        run_id=run_id,
        evaluated_at=now,
        total_records=150,
        net_variance_usd=-45.20,
        stp_rate=0.9250,
    )
    tampered = PostgresAuditAdapter.calculate_checksum(
        run_id=run_id,
        evaluated_at=now,
        total_records=150,
        net_variance_usd=-45.21,  # Alteración de un centavo
        stp_rate=0.9250,
    )
    assert original != tampered


def test_parquet_fallback_when_postgres_unavailable(tmp_path: Path):
    """Si PostgreSQL no está disponible, persiste de forma inmutable en Parquet."""
    adapter = PostgresAuditAdapter(
        connection_string=None,  # Sin conexión a DB
        fallback_dir=tmp_path,
    )

    now = datetime.now(UTC)
    run_id = str(uuid4())
    checksum = adapter.calculate_checksum(run_id, now, 100, 12.50, 0.95)

    record = AuditRunRecord(
        run_id=run_id,
        evaluated_at=now,
        total_records=100,
        stp_rate=0.95,
        net_variance_usd=12.50,
        status="SUCCESS",
        status_counts={"MATCHED": 95, "VARIANCE": 5},
        checksum_sha256=checksum,
    )

    persisted = adapter.record_run(record)
    assert persisted.storage_engine == "PARQUET_FALLBACK"

    # Verificar existencia y contenido físico del Parquet
    history_file = tmp_path / "audit_runs_history.parquet"
    assert history_file.exists()

    df = pl.read_parquet(history_file)
    assert df.height == 1
    assert df["run_id"][0] == run_id
    assert df["checksum_sha256"][0] == checksum


def test_get_latest_runs_empty_and_populated(tmp_path: Path):
    """Recupera la lista histórica de corridas ordenada de más reciente a más antigua."""
    adapter = PostgresAuditAdapter(
        connection_string=None,
        fallback_dir=tmp_path,
    )

    # 1. Vacío
    assert adapter.get_latest_runs(10) == []

    # 2. Registrar dos corridas en orden cronológico
    t1 = datetime(2026, 10, 28, 10, 0, 0)
    t2 = datetime(2026, 10, 29, 10, 0, 0)

    rec1 = AuditRunRecord(
        run_id="run-1",
        evaluated_at=t1,
        total_records=50,
        stp_rate=0.90,
        net_variance_usd=5.0,
        status="WARNING",
        status_counts={"MATCHED": 45, "FLAGGED": 5},
        checksum_sha256="hash1",
    )
    rec2 = AuditRunRecord(
        run_id="run-2",
        evaluated_at=t2,
        total_records=80,
        stp_rate=0.98,
        net_variance_usd=0.0,
        status="SUCCESS",
        status_counts={"MATCHED": 80},
        checksum_sha256="hash2",
    )

    adapter.record_run(rec1)
    adapter.record_run(rec2)

    runs = adapter.get_latest_runs(10)
    assert len(runs) == 2
    # El primero debe ser el más reciente (t2 / run-2)
    assert runs[0].run_id == "run-2"
    assert runs[1].run_id == "run-1"
    assert runs[0].storage_engine == "PARQUET_FALLBACK"
