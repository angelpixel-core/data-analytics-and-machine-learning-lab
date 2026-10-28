"""Adaptadores de notificaciones de incidentes FinOps (Webhooks Slack/Teams/WhatsApp y Rich)."""

from reconciliation.infrastructure.notifications.rich_console_adapter import RichConsoleAdapter
from reconciliation.infrastructure.notifications.webhook_notifier_adapter import (
    MultiChannelWebhookAdapter,
)

__all__ = [
    "MultiChannelWebhookAdapter",
    "RichConsoleAdapter",
]
