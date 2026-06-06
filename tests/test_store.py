"""Part of Stripe Subscription Example by Viprasol Tech Private Limited (https://viprasol.com).

Tests for the in-memory subscription store.
"""

from __future__ import annotations

from stripe_subscription_example import (
    Subscription,
    SubscriptionStatus,
    SubscriptionStore,
)


def _sub(sub_id: str = "sub_1", customer: str = "cus_1") -> Subscription:
    return Subscription(
        id=sub_id,
        customer_id=customer,
        status=SubscriptionStatus.ACTIVE,
        price_id="price_1",
        current_period_end=0,
    )


def test_upsert_and_get() -> None:
    store = SubscriptionStore()
    store.upsert(_sub())
    fetched = store.get("sub_1")
    assert fetched is not None
    assert fetched.customer_id == "cus_1"


def test_set_status_updates_existing() -> None:
    store = SubscriptionStore()
    store.upsert(_sub())
    updated = store.set_status("sub_1", SubscriptionStatus.CANCELED)
    assert updated is not None
    assert updated.status is SubscriptionStatus.CANCELED


def test_set_status_missing_returns_none() -> None:
    store = SubscriptionStore()
    assert store.set_status("nope", SubscriptionStatus.ACTIVE) is None


def test_list_for_customer_filters() -> None:
    store = SubscriptionStore()
    store.upsert(_sub("sub_1", "cus_1"))
    store.upsert(_sub("sub_2", "cus_2"))
    assert {s.id for s in store.list_for_customer("cus_1")} == {"sub_1"}


def test_clear_empties_store() -> None:
    store = SubscriptionStore()
    store.upsert(_sub())
    store.clear()
    assert store.all() == []
