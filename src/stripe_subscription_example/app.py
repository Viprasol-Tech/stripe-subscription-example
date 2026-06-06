"""Part of Stripe Subscription Example by Viprasol Tech Private Limited (https://viprasol.com).

FastAPI application factory wiring the gateway, store, and webhook processor
together into HTTP endpoints:

* ``POST /checkout-session`` — start a subscription Checkout Session.
* ``POST /portal-session``   — open the Customer Portal.
* ``POST /webhook``          — receive signed subscription-lifecycle events.
* ``GET  /subscriptions/{customer_id}`` — inspect stored subscription state.
* ``GET  /healthz``          — liveness probe.
"""

# NOTE: ``from __future__ import annotations`` is intentionally NOT used here.
# FastAPI must evaluate the ``Annotated[..., Depends(...)]`` markers at runtime,
# and the dependency providers are closures local to ``create_app`` — stringised
# annotations could not be resolved against module globals.

from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from pydantic import BaseModel, Field

from stripe_subscription_example.gateway import (
    FakeStripe,
    SignatureVerificationError,
    StripeGateway,
)
from stripe_subscription_example.store import SubscriptionStore
from stripe_subscription_example.webhooks import WebhookProcessor


class CheckoutRequest(BaseModel):
    """Request body for creating a Checkout Session."""

    customer_id: str = Field(..., min_length=1)
    price_id: str = Field(..., min_length=1)
    success_url: str = Field(..., min_length=1)
    cancel_url: str = Field(..., min_length=1)


class PortalRequest(BaseModel):
    """Request body for creating a Customer Portal session."""

    customer_id: str = Field(..., min_length=1)
    return_url: str = Field(..., min_length=1)


def create_app(
    gateway: StripeGateway | None = None,
    store: SubscriptionStore | None = None,
) -> FastAPI:
    """Build a configured :class:`~fastapi.FastAPI` application.

    Dependencies default to the deterministic :class:`FakeStripe` and an
    in-memory :class:`SubscriptionStore`, so the app runs fully offline.
    """
    gateway = gateway or FakeStripe()
    store = store or SubscriptionStore()
    processor = WebhookProcessor(store)

    app = FastAPI(
        title="Stripe Subscription Example",
        version="0.1.0",
        summary="Stripe subscriptions starter by Viprasol Tech.",
    )

    def get_gateway() -> StripeGateway:
        return gateway

    def get_store() -> SubscriptionStore:
        return store

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/checkout-session", status_code=status.HTTP_201_CREATED)
    def checkout_session(
        body: CheckoutRequest,
        gw: Annotated[StripeGateway, Depends(get_gateway)],
    ) -> dict[str, str]:
        try:
            session = gw.create_checkout_session(
                customer_id=body.customer_id,
                price_id=body.price_id,
                success_url=body.success_url,
                cancel_url=body.cancel_url,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"id": session.id, "url": session.url}

    @app.post("/portal-session", status_code=status.HTTP_201_CREATED)
    def portal_session(
        body: PortalRequest,
        gw: Annotated[StripeGateway, Depends(get_gateway)],
    ) -> dict[str, str]:
        try:
            session = gw.create_portal_session(
                customer_id=body.customer_id,
                return_url=body.return_url,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"id": session.id, "url": session.url}

    @app.post("/webhook")
    async def webhook(
        request: Request,
        stripe_signature: Annotated[str | None, Header()] = None,
    ) -> dict[str, object]:
        if stripe_signature is None:
            raise HTTPException(status_code=400, detail="Missing Stripe-Signature")
        payload = await request.body()
        try:
            event = gateway.construct_event(
                payload=payload, signature_header=stripe_signature
            )
        except SignatureVerificationError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        result = processor.process(event)
        return {"received": True, "result": result}

    @app.get("/subscriptions/{customer_id}")
    def list_subscriptions(
        customer_id: str,
        st: Annotated[SubscriptionStore, Depends(get_store)],
    ) -> dict[str, object]:
        subs = st.list_for_customer(customer_id)
        return {"subscriptions": [s.to_dict() for s in subs]}

    return app
