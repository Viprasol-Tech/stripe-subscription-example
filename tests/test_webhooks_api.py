"""Part of Stripe Subscription Example by Viprasol Tech Private Limited (https://viprasol.com).

End-to-end tests for the HTTP endpoints and webhook lifecycle handling.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from stripe_subscription_example import FakeStripe, SubscriptionStore
from stripe_subscription_example.models import Subscription
from stripe_subscription_example.webhooks import WebhookProcessor

from .conftest import post_event, subscription_event


def test_healthz(client: TestClient) -> None:
    assert client.get("/healthz").json() == {"status": "ok"}


def test_create_checkout_session(client: TestClient) -> None:
    resp = client.post(
        "/checkout-session",
        json={
            "customer_id": "cus_1",
            "price_id": "price_1",
            "success_url": "https://x/ok",
            "cancel_url": "https://x/no",
        },
    )
    assert resp.status_code == 201
    assert resp.json()["url"].startswith("https://checkout.stripe.test/")


def test_create_portal_session(client: TestClient) -> None:
    resp = client.post(
        "/portal-session",
        json={"customer_id": "cus_1", "return_url": "https://x/account"},
    )
    assert resp.status_code == 201
    assert resp.json()["url"].startswith("https://billing.stripe.test/")


def test_webhook_requires_signature(client: TestClient) -> None:
    resp = client.post("/webhook", content=b"{}")
    assert resp.status_code == 400


def test_webhook_rejects_invalid_signature(client: TestClient) -> None:
    resp = client.post(
        "/webhook",
        content=b'{"id": "evt_1"}',
        headers={"Stripe-Signature": "t=1,v1=bad"},
    )
    assert resp.status_code == 400


def test_subscription_created_then_listed(
    client: TestClient, gateway: FakeStripe
) -> None:
    resp = post_event(client, gateway, subscription_event("evt_1"))
    assert resp.status_code == 200
    assert resp.json()["result"]["status"] == "ok"
    listing = client.get("/subscriptions/cus_1").json()["subscriptions"]
    assert listing[0]["status"] == "active"
    assert listing[0]["price_id"] == "price_monthly"


def test_webhook_idempotency(client: TestClient, gateway: FakeStripe) -> None:
    event = subscription_event("evt_dup")
    first = post_event(client, gateway, event)
    second = post_event(client, gateway, event)
    assert first.json()["result"]["status"] == "ok"
    assert second.json()["result"]["status"] == "duplicate"


def test_failed_event_is_applied_when_redelivered() -> None:
    class FlakyStore(SubscriptionStore):
        failures = 1

        def upsert(self, subscription: Subscription) -> Subscription:
            if self.failures:
                self.failures -= 1
                raise ConnectionError("database unavailable")
            return super().upsert(subscription)

    store = FlakyStore()
    processor = WebhookProcessor(store)
    event = subscription_event("evt_retry")

    with pytest.raises(ConnectionError):
        processor.process(event)
    assert not processor.already_processed("evt_retry")

    assert processor.process(event)["status"] == "ok"
    assert store.get("sub_1") is not None
    assert processor.process(event)["status"] == "duplicate"


def test_subscription_deleted_marks_canceled(
    client: TestClient, gateway: FakeStripe
) -> None:
    post_event(client, gateway, subscription_event("evt_1"))
    post_event(
        client,
        gateway,
        subscription_event("evt_2", "customer.subscription.deleted", status="canceled"),
    )
    listing = client.get("/subscriptions/cus_1").json()["subscriptions"]
    assert listing[0]["status"] == "canceled"


def test_invoice_paid_marks_active(client: TestClient, gateway: FakeStripe) -> None:
    post_event(
        client,
        gateway,
        subscription_event("evt_1", status="past_due"),
    )
    invoice_event = {
        "id": "evt_inv_1",
        "type": "invoice.paid",
        "data": {"object": {"subscription": "sub_1"}},
    }
    post_event(client, gateway, invoice_event)
    listing = client.get("/subscriptions/cus_1").json()["subscriptions"]
    assert listing[0]["status"] == "active"


def test_invoice_failed_marks_past_due(client: TestClient, gateway: FakeStripe) -> None:
    post_event(client, gateway, subscription_event("evt_1", status="active"))
    invoice_event = {
        "id": "evt_inv_2",
        "type": "invoice.payment_failed",
        "data": {"object": {"subscription": "sub_1"}},
    }
    post_event(client, gateway, invoice_event)
    listing = client.get("/subscriptions/cus_1").json()["subscriptions"]
    assert listing[0]["status"] == "past_due"


def test_unknown_event_type_ignored(client: TestClient, gateway: FakeStripe) -> None:
    event = {"id": "evt_x", "type": "charge.refunded", "data": {"object": {}}}
    resp = post_event(client, gateway, event)
    assert resp.json()["result"]["status"] == "ignored"
