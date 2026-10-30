"""Adaptador de persistencia transaccional en PostgreSQL con fallback inmutable a Parquet."""

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime
from pathlib import Path

import polars as pl

from reconciliation.reconciliation_engine.application.ports.storage import (
    AuditRunRecord,
    AuditRunRepositoryPort,
)


class PostgresAuditAdapter(AuditRunRepositoryPort):
    """Persistencia de corridas de conciliación en PostgreSQL con fallback automático a Parquet."""

    def __init__(
        self,
        connection_string: str | None = None,
        fallback_dir: Path | None = None,
    ) -> None:
        self.connection_string = connection_string or os.getenv("DATABASE_URL")
        self.fallback_dir = fallback_dir or Path("projects/proj-01-reconciliation/data/processed")

    @staticmethod
    def calculate_checksum(
        run_id: str,
        evaluated_at: datetime,
        total_records: int,
        net_variance_usd: float,
        stp_rate: float,
    ) -> str:
        """Calcula el hash criptográfico SHA-256 inmutable de la corrida."""
        payload = (
            f"{run_id}:{evaluated_at.isoformat()}:{total_records}:"
            f"{net_variance_usd:.2f}:{stp_rate:.4f}"
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def record_run(self, record: AuditRunRecord) -> AuditRunRecord:
        """Registra la corrida en PostgreSQL si está disponible; de lo contrario, en Parquet."""
        if self.connection_string:
            try:
                import psycopg2

                with psycopg2.connect(self.connection_string, connect_timeout=2) as conn:
                    with conn.cursor() as cur:
                        cur.execute(
                            """
                            CREATE TABLE IF NOT EXISTS audit_runs (
                                run_id UUID PRIMARY KEY,
                                evaluated_at TIMESTAMPTZ NOT NULL,
                                total_records INTEGER NOT NULL,
                                stp_rate NUMERIC(6, 4) NOT NULL,
                                net_variance_usd NUMERIC(14, 2) NOT NULL,
                                status VARCHAR(32) NOT NULL,
                                status_counts JSONB NOT NULL,
                                checksum_sha256 VARCHAR(64) NOT NULL,
                                created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                            );
                            CREATE INDEX IF NOT EXISTS idx_audit_runs_evaluated_at
                            ON audit_runs (evaluated_at DESC);
                            """
                        )
                        cur.execute(
                            """
                            INSERT INTO audit_runs (
                                run_id, evaluated_at, total_records, stp_rate,
                                net_variance_usd, status, status_counts, checksum_sha256
                            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                            """,
                            (
                                record.run_id,
                                record.evaluated_at,
                                record.total_records,
                                record.stp_rate,
                                record.net_variance_usd,
                                record.status,
                                json.dumps(record.status_counts),
                                record.checksum_sha256,
                            ),
                        )
                    conn.commit()

                return AuditRunRecord(
                    run_id=record.run_id,
                    evaluated_at=record.evaluated_at,
                    total_records=record.total_records,
                    stp_rate=record.stp_rate,
                    net_variance_usd=record.net_variance_usd,
                    status=record.status,
                    status_counts=record.status_counts,
                    checksum_sha256=record.checksum_sha256,
                    storage_engine="POSTGRESQL",
                )
            except Exception:
                # Ante cualquier error de red o timeout con PostgreSQL, activar fallback
                pass

        return self._record_fallback_parquet(record)

    def _record_fallback_parquet(self, record: AuditRunRecord) -> AuditRunRecord:
        """Persiste la corrida en el archivo histórico local Parquet."""
        self.fallback_dir.mkdir(parents=True, exist_ok=True)
        history_file = self.fallback_dir / "audit_runs_history.parquet"

        new_row = pl.DataFrame(
            {
                "run_id": [record.run_id],
                "evaluated_at": [record.evaluated_at],
                "total_records": [record.total_records],
                "stp_rate": [record.stp_rate],
                "net_variance_usd": [record.net_variance_usd],
                "status": [record.status],
                "status_counts_json": [json.dumps(record.status_counts)],
                "checksum_sha256": [record.checksum_sha256],
                "created_at": [datetime.now()],
            }
        )

        if history_file.exists():
            existing_df = pl.read_parquet(history_file)
            # Evitar duplicados por run_id
            existing_filtered = existing_df.filter(pl.col("run_id") != record.run_id)
            combined_df = pl.concat([existing_filtered, new_row])
        else:
            combined_df = new_row

        combined_df.write_parquet(history_file)

        return AuditRunRecord(
            run_id=record.run_id,
            evaluated_at=record.evaluated_at,
            total_records=record.total_records,
            stp_rate=record.stp_rate,
            net_variance_usd=record.net_variance_usd,
            status=record.status,
            status_counts=record.status_counts,
            checksum_sha256=record.checksum_sha256,
            storage_engine="PARQUET_FALLBACK",
        )

    def get_latest_runs(self, limit: int = 10) -> list[AuditRunRecord]:
        """Obtiene las corridas históricas desde PostgreSQL o Parquet."""
        if self.connection_string:
            try:
                import psycopg2

                with psycopg2.connect(self.connection_string, connect_timeout=2) as conn:
                    with conn.cursor() as cur:
                        cur.execute(
                            """
                            SELECT run_id, evaluated_at, total_records, stp_rate,
                                   net_variance_usd, status, status_counts, checksum_sha256
                            FROM audit_runs
                            ORDER BY evaluated_at DESC
                            LIMIT %s;
                            """,
                            (limit,),
                        )
                        rows = cur.fetchall()

                        return [
                            AuditRunRecord(
                                run_id=str(r[0]),
                                evaluated_at=r[1],
                                total_records=int(r[2]),
                                stp_rate=float(r[3]),
                                net_variance_usd=float(r[4]),
                                status=str(r[5]),
                                status_counts=r[6] if isinstance(r[6], dict) else json.loads(r[6]),
                                checksum_sha256=str(r[7]),
                                storage_engine="POSTGRESQL",
                            )
                            for r in rows
                        ]
            except Exception:
                pass

        return self._get_latest_from_parquet(limit)

    def _get_latest_from_parquet(self, limit: int = 10) -> list[AuditRunRecord]:
        """Recupera el historial de corridas desde el archivo Parquet."""
        history_file = self.fallback_dir / "audit_runs_history.parquet"
        if not history_file.exists():
            return []

        df = pl.read_parquet(history_file).sort("evaluated_at", descending=True).head(limit)
        results: list[AuditRunRecord] = []
        for row in df.iter_rows(named=True):
            counts = json.loads(row["status_counts_json"])
            results.append(
                AuditRunRecord(
                    run_id=row["run_id"],
                    evaluated_at=row["evaluated_at"],
                    total_records=int(row["total_records"]),
                    stp_rate=float(row["stp_rate"]),
                    net_variance_usd=float(row["net_variance_usd"]),
                    status=row["status"],
                    status_counts=counts,
                    checksum_sha256=row["checksum_sha256"],
                    storage_engine="PARQUET_FALLBACK",
                )
            )
        return results
