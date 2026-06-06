"""Part of Stripe Subscription Example by Viprasol Tech Private Limited (https://viprasol.com).

End-to-end offline demo: create a Checkout Session, deliver a signed
``customer.subscription.created`` webhook, then read back the stored state.

Run with::

    python examples/demo.py
"""

from __future__ import annotations

import json

from fastapi.testclient import TestClient

from stripe_subscription_example import FakeStripe, SubscriptionStore, create_app


def main() -> None:
    gateway = FakeStripe()
    store = SubscriptionStore()
    client = TestClient(create_app(gateway=gateway, store=store))

    checkout = client.post(
        "/checkout-session",
        json={
            "customer_id": "cus_demo",
            "price_id": "price_monthly",
            "success_url": "https://example.com/ok",
            "cancel_url": "https://example.com/no",
        },
    )
    print("checkout:", checkout.json())

    event = {
        "id": "evt_demo_1",
        "type": "customer.subscription.created",
        "data": {
            "object": {
                "id": "sub_demo",
                "customer": "cus_demo",
                "status": "active",
                "current_period_end": 1893456000,
                "items": {"data": [{"price": {"id": "price_monthly"}}]},
            }
        },
    }
    payload = json.dumps(event).encode()
    signature = gateway.sign_payload(payload)
    webhook = client.post(
        "/webhook",
        content=payload,
        headers={"Stripe-Signature": signature, "Content-Type": "application/json"},
    )
    print("webhook:", webhook.json())

    listing = client.get("/subscriptions/cus_demo")
    print("subscriptions:", listing.json())


if __name__ == "__main__":
    main()
