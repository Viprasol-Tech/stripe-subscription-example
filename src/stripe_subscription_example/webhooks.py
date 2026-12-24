"""Part of Stripe Subscription Example by Viprasol Tech Private Limited (https://viprasol.com).

Subscription-lifecycle webhook handling with idempotency.

Supported events:

* ``customer.subscription.created`` / ``.updated`` — upsert the subscription.
* ``customer.subscription.deleted`` — mark the subscription canceled.
* ``invoice.paid`` — mark the related subscription active.
* ``invoice.payment_failed`` — mark the related subscription past due.

Each event id is recorded so re-delivered events are ignored (idempotency).
"""

from __future__ import annotations

import threading
from typing import Any

from stripe_subscription_example.models import Subscription, SubscriptionStatus
from stripe_subscription_example.store import SubscriptionStore

_STATUS_MAP = {
    "incomplete": SubscriptionStatus.INCOMPLETE,
    "active": SubscriptionStatus.ACTIVE,
    "trialing": SubscriptionStatus.ACTIVE,
    "past_due": SubscriptionStatus.PAST_DUE,
    "canceled": SubscriptionStatus.CANCELED,
    "unpaid": SubscriptionStatus.PAST_DUE,
}


class WebhookProcessor:
    """Apply Stripe webhook events to a :class:`SubscriptionStore`."""

    def __init__(self, store: SubscriptionStore) -> None:
        self._store = store
        self._lock = threading.Lock()
        self._processed: set[str] = set()

    def already_processed(self, event_id: str) -> bool:
        """Return whether an event id has already been applied."""
        with self._lock:
            return event_id in self._processed

    def process(self, event: dict[str, Any]) -> dict[str, Any]:
        """Apply a single webhook event idempotently.

        Returns a small result dict describing what happened. Re-delivered
        events (same ``id``) are acknowledged without being re-applied.
        """
        event_id = str(event.get("id", ""))
        if not event_id:
            return {"status": "ignored", "reason": "missing event id"}

        with self._lock:
            if event_id in self._processed:
                return {"status": "duplicate", "event_id": event_id}
            self._processed.add(event_id)

        event_type = str(event.get("type", ""))
        data_object = event.get("data", {}).get("object", {})
        handler = {
            "customer.subscription.created": self._on_subscription_upsert,
            "customer.subscription.updated": self._on_subscription_upsert,
            "customer.subscription.deleted": self._on_subscription_deleted,
            "invoice.paid": self._on_invoice_paid,
            "invoice.payment_failed": self._on_invoice_failed,
        }.get(event_type)

        if handler is None:
            return {"status": "ignored", "event_type": event_type}
        try:
            return handler(data_object)
        except Exception:
            # Release the id so Stripe's retry is applied, not seen as a duplicate.
            with self._lock:
                self._processed.discard(event_id)
            raise

    def _on_subscription_upsert(self, obj: dict[str, Any]) -> dict[str, Any]:
        subscription = _subscription_from_object(obj)
        self._store.upsert(subscription)
        return {"status": "ok", "subscription_id": subscription.id}

    def _on_subscription_deleted(self, obj: dict[str, Any]) -> dict[str, Any]:
        sub_id = str(obj.get("id", ""))
        updated = self._store.set_status(sub_id, SubscriptionStatus.CANCELED)
        if updated is None:
            # Persist a canceled record even if we never saw it created.
            self._store.upsert(_subscription_from_object(obj, force_status="canceled"))
        return {"status": "ok", "subscription_id": sub_id}

    def _on_invoice_paid(self, obj: dict[str, Any]) -> dict[str, Any]:
        return self._set_invoice_status(obj, SubscriptionStatus.ACTIVE)

    def _on_invoice_failed(self, obj: dict[str, Any]) -> dict[str, Any]:
        return self._set_invoice_status(obj, SubscriptionStatus.PAST_DUE)

    def _set_invoice_status(
        self, obj: dict[str, Any], status: SubscriptionStatus
    ) -> dict[str, Any]:
        sub_id = str(obj.get("subscription", ""))
        if not sub_id:
            return {"status": "ignored", "reason": "invoice without subscription"}
        updated = self._store.set_status(sub_id, status)
        if updated is None:
            return {"status": "ignored", "reason": "unknown subscription"}
        return {"status": "ok", "subscription_id": sub_id}


def _subscription_from_object(
    obj: dict[str, Any], *, force_status: str | None = None
) -> Subscription:
    """Build a :class:`Subscription` from a Stripe subscription object."""
    raw_status = force_status or str(obj.get("status", "incomplete"))
    status = _STATUS_MAP.get(raw_status, SubscriptionStatus.INCOMPLETE)
    items = obj.get("items", {}).get("data", [])
    price_id = ""
    if items:
        price_id = str(items[0].get("price", {}).get("id", ""))
    return Subscription(
        id=str(obj.get("id", "")),
        customer_id=str(obj.get("customer", "")),
        status=status,
        price_id=price_id,
        current_period_end=int(obj.get("current_period_end", 0)),
    )
