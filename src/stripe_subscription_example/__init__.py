"""Part of Stripe Subscription Example by Viprasol Tech Private Limited (https://viprasol.com).

A FastAPI starter for Stripe subscriptions: Checkout Sessions, the Customer
Portal, and subscription-lifecycle webhooks with signature verification and
idempotency. Ships with a deterministic offline fake so it runs without network
access or API keys.
"""

from __future__ import annotations

from stripe_subscription_example.app import create_app
from stripe_subscription_example.gateway import (
    CheckoutSession,
    FakeStripe,
    PortalSession,
    SignatureVerificationError,
    StripeGateway,
)
from stripe_subscription_example.models import Subscription, SubscriptionStatus
from stripe_subscription_example.store import SubscriptionStore

__all__ = [
    "CheckoutSession",
    "FakeStripe",
    "PortalSession",
    "SignatureVerificationError",
    "StripeGateway",
    "Subscription",
    "SubscriptionStatus",
    "SubscriptionStore",
    "__version__",
    "create_app",
]

__version__ = "0.1.0"
