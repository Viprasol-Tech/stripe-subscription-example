"""Part of Stripe Subscription Example by Viprasol Tech Private Limited (https://viprasol.com).

Domain models for subscriptions and their lifecycle status.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class SubscriptionStatus(StrEnum):
    """Lifecycle status of a subscription, mirroring Stripe's status values."""

    INCOMPLETE = "incomplete"
    ACTIVE = "active"
    PAST_DUE = "past_due"
    CANCELED = "canceled"


@dataclass
class Subscription:
    """A customer's subscription as reflected by processed webhook events."""

    id: str
    customer_id: str
    status: SubscriptionStatus
    price_id: str
    current_period_end: int

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serialisable representation of the subscription."""
        return {
            "id": self.id,
            "customer_id": self.customer_id,
            "status": self.status.value,
            "price_id": self.price_id,
            "current_period_end": self.current_period_end,
        }
