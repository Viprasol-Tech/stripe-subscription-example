"""Part of Stripe Subscription Example by Viprasol Tech Private Limited (https://viprasol.com).

A small thread-safe in-memory subscription store that reflects webhook state.

In production you would back this with a real database; the interface is kept
intentionally narrow so swapping the implementation is trivial.
"""

from __future__ import annotations

import threading

from stripe_subscription_example.models import Subscription, SubscriptionStatus


class SubscriptionStore:
    """In-memory store of subscriptions keyed by subscription id."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._subscriptions: dict[str, Subscription] = {}

    def upsert(self, subscription: Subscription) -> Subscription:
        """Insert or replace a subscription, returning the stored value."""
        with self._lock:
            self._subscriptions[subscription.id] = subscription
            return subscription

    def get(self, subscription_id: str) -> Subscription | None:
        """Return a subscription by id, or ``None`` if it is not present."""
        with self._lock:
            return self._subscriptions.get(subscription_id)

    def set_status(
        self, subscription_id: str, status: SubscriptionStatus
    ) -> Subscription | None:
        """Update the status of an existing subscription.

        Returns the updated subscription, or ``None`` if it does not exist.
        """
        with self._lock:
            existing = self._subscriptions.get(subscription_id)
            if existing is None:
                return None
            existing.status = status
            return existing

    def list_for_customer(self, customer_id: str) -> list[Subscription]:
        """Return all subscriptions belonging to a given customer."""
        with self._lock:
            return [
                sub
                for sub in self._subscriptions.values()
                if sub.customer_id == customer_id
            ]

    def all(self) -> list[Subscription]:
        """Return every stored subscription."""
        with self._lock:
            return list(self._subscriptions.values())

    def clear(self) -> None:
        """Remove every subscription (useful for tests)."""
        with self._lock:
            self._subscriptions.clear()
