"""Paquete principal de conciliación financiera (Vertical Slice Architecture).

Componentes Autónomos:
- `shared_kernel`: Value Objects y eventos transversales (Money, Currency, AuditStatus).
- `reconciliation_engine`: Ingestión de datos, motor OLAP DuckDB y consultas de resumen/ranking.
- `finops_monitoring`: Guardrails de SLAs, severidades y webhooks (Slack/Teams/WhatsApp).
- `audit_reporting`: Generador programático OpenPyXL del modelo Excel interactivo.
- `rca_analytics`: Consultas de causa raíz (RCA) y aplicación interactiva Marimo.
- `interfaces`: CLI Typer centralizada y contenedor de inyección de dependencias.
"""

from __future__ import annotations

from reconciliation.interfaces.cli.container import (
    ReconciliationContainer,
    build_container,
)
from reconciliation.shared_kernel import (
    AuditStatus,
    Currency,
    CurrencyMismatchError,
    DomainEvent,
    Money,
    PaymentDirection,
    ProviderName,
)

__version__ = "1.0.0"

__all__ = [
    "AuditStatus",
    "Currency",
    "CurrencyMismatchError",
    "DomainEvent",
    "Money",
    "PaymentDirection",
    "ProviderName",
    "ReconciliationContainer",
    "__version__",
    "build_container",
]
