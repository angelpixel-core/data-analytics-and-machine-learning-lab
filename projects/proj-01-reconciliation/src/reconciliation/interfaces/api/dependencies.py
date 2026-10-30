"""Dependencias inyectables para los endpoints de FastAPI."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from reconciliation.interfaces.cli.container import ReconciliationContainer, build_container


def get_project_root() -> Path:
    """Calcula y devuelve la ruta raíz canónica de `proj-01-reconciliation`."""
    return Path(__file__).resolve().parents[4]


@lru_cache(maxsize=1)
def get_container() -> ReconciliationContainer:
    """Proveedor singleton del contenedor de dependencias para FastAPI."""
    return build_container()
