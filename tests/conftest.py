"""Part of Stripe Subscription Example by Viprasol Tech Private Limited (https://viprasol.com).

Shared pytest fixtures.
"""

from __future__ import annotations

import json
from typing import Any

import pytest
from fastapi.testclient import TestClient

from stripe_subscription_example import FakeStripe, SubscriptionStore, create_app


@pytest.fixture
def gateway() -> FakeStripe:
    return FakeStripe()


@pytest.fixture
def store() -> SubscriptionStore:
    return SubscriptionStore()


@pytest.fixture
def client(gateway: FakeStripe, store: SubscriptionStore) -> TestClient:
    return TestClient(create_app(gateway=gateway, store=store))


def post_event(client: TestClient, gateway: FakeStripe, event: dict[str, Any]) -> Any:
    """Sign and POST a webhook event, returning the response."""
    payload = json.dumps(event).encode()
    signature = gateway.sign_payload(payload)
    return client.post(
        "/webhook",
        content=payload,
        headers={"Stripe-Signature": signature},
    )


def subscription_event(
    event_id: str,
    event_type: str = "customer.subscription.created",
    *,
    sub_id: str = "sub_1",
    customer: str = "cus_1",
    status: str = "active",
) -> dict[str, Any]:
    """Build a subscription lifecycle event payload."""
    return {
        "id": event_id,
        "type": event_type,
        "data": {
            "object": {
                "id": sub_id,
                "customer": customer,
                "status": status,
                "current_period_end": 1893456000,
                "items": {"data": [{"price": {"id": "price_monthly"}}]},
            }
        },
    }
