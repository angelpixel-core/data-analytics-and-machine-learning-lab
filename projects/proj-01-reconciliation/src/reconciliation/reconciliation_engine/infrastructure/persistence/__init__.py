"""Adaptadores de persistencia relacional y almacenamiento Parquet."""

from .duckdb_adapter import DuckDBAdapter
from .parquet_storage_adapter import ParquetStorageAdapter

__all__ = ["DuckDBAdapter", "ParquetStorageAdapter"]
