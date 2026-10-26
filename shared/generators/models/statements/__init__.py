"""Modelos de datos para extractos externos de proveedores bancarios y pasarelas."""

from shared.generators.models.statements.paypal import PayPalStatementRow
from shared.generators.models.statements.wise import WiseStatementRow

__all__ = ["PayPalStatementRow", "WiseStatementRow"]
