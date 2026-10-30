"""Adaptadores de persistencia relacional y almacenamiento Parquet."""

from .duckdb_adapter import DuckDBAdapter
from .parquet_storage_adapter import ParquetStorageAdapter
from .postgres_audit_adapter import PostgresAuditAdapter

__all__ = ["DuckDBAdapter", "ParquetStorageAdapter", "PostgresAuditAdapter"]
