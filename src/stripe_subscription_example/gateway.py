"""Part of Stripe Subscription Example by Viprasol Tech Private Limited (https://viprasol.com).

The :class:`StripeGateway` abstraction plus a deterministic :class:`FakeStripe`
implementation so the whole project runs fully offline, with no network access
or API keys.

Webhook signature verification mirrors Stripe's scheme: an HMAC-SHA256 over
``{timestamp}.{payload}`` keyed by the signing secret, compared against the
``v1`` entry of the ``Stripe-Signature`` header. The fake exposes
:meth:`FakeStripe.sign_payload` so tests can produce valid signatures.
"""

from __future__ import annotations

import hashlib
import hmac
import itertools
import json
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


class SignatureVerificationError(Exception):
    """Raised when a webhook signature fails verification."""


@dataclass
class CheckoutSession:
    """A minimal Checkout Session, returned when starting a subscription."""

    id: str
    url: str
    customer_id: str
    mode: str = "subscription"


@dataclass
class PortalSession:
    """A minimal Customer Portal session."""

    id: str
    url: str
    customer_id: str


class StripeGateway(ABC):
    """Abstract interface to the Stripe API used by the application."""

    @abstractmethod
    def create_checkout_session(
        self, *, customer_id: str, price_id: str, success_url: str, cancel_url: str
    ) -> CheckoutSession:
        """Create a Checkout Session for a new subscription."""

    @abstractmethod
    def create_portal_session(
        self, *, customer_id: str, return_url: str
    ) -> PortalSession:
        """Create a Customer Portal session for managing a subscription."""

    @abstractmethod
    def construct_event(
        self, *, payload: bytes, signature_header: str, tolerance: int = 300
    ) -> dict[str, Any]:
        """Verify a webhook signature and return the parsed event.

        Raises :class:`SignatureVerificationError` if verification fails.
        """


def _compute_signature(secret: str, timestamp: int, payload: bytes) -> str:
    """Return the hex HMAC-SHA256 of ``{timestamp}.{payload}``."""
    signed = f"{timestamp}.".encode() + payload
    return hmac.new(secret.encode(), signed, hashlib.sha256).hexdigest()


class FakeStripe(StripeGateway):
    """Deterministic, offline implementation of :class:`StripeGateway`.

    No network calls are made. Ids are generated from a monotonically
    increasing counter so behaviour is reproducible in tests.
    """

    def __init__(self, *, webhook_secret: str = "whsec_test_secret") -> None:
        self.webhook_secret = webhook_secret
        self._counter = itertools.count(1)

    def _next(self, prefix: str) -> str:
        return f"{prefix}_{next(self._counter):08d}"

    def create_checkout_session(
        self, *, customer_id: str, price_id: str, success_url: str, cancel_url: str
    ) -> CheckoutSession:
        session_id = self._next("cs")
        # The success/cancel/price inputs would be sent to Stripe in real life;
        # here we only validate they are present so callers fail loudly.
        if not price_id:
            raise ValueError("price_id is required")
        if not success_url or not cancel_url:
            raise ValueError("success_url and cancel_url are required")
        return CheckoutSession(
            id=session_id,
            url=f"https://checkout.stripe.test/{session_id}",
            customer_id=customer_id,
        )

    def create_portal_session(
        self, *, customer_id: str, return_url: str
    ) -> PortalSession:
        if not return_url:
            raise ValueError("return_url is required")
        session_id = self._next("bps")
        return PortalSession(
            id=session_id,
            url=f"https://billing.stripe.test/{session_id}",
            customer_id=customer_id,
        )

    def sign_payload(self, payload: bytes, *, timestamp: int | None = None) -> str:
        """Produce a valid ``Stripe-Signature`` header for ``payload``.

        Exposed for tests and the example script so callers can construct
        signed webhook requests without the real Stripe SDK.
        """
        ts = int(time.time()) if timestamp is None else timestamp
        signature = _compute_signature(self.webhook_secret, ts, payload)
        return f"t={ts},v1={signature}"

    def construct_event(
        self, *, payload: bytes, signature_header: str, tolerance: int = 300
    ) -> dict[str, Any]:
        timestamp, signatures = self._parse_header(signature_header)
        expected = _compute_signature(self.webhook_secret, timestamp, payload)
        if not any(
            hmac.compare_digest(expected, candidate) for candidate in signatures
        ):
            raise SignatureVerificationError("No matching v1 signature found")
        if tolerance > 0 and abs(int(time.time()) - timestamp) > tolerance:
            raise SignatureVerificationError("Timestamp outside the tolerance zone")
        try:
            event: dict[str, Any] = json.loads(payload.decode())
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SignatureVerificationError("Payload is not valid JSON") from exc
        return event

    @staticmethod
    def _parse_header(header: str) -> tuple[int, list[str]]:
        """Parse a ``Stripe-Signature`` header into a timestamp and v1 values."""
        timestamp: int | None = None
        signatures: list[str] = []
        for part in header.split(","):
            key, _, value = part.strip().partition("=")
            if key == "t":
                try:
                    timestamp = int(value)
                except ValueError as exc:
                    raise SignatureVerificationError(
                        "Invalid timestamp in signature header"
                    ) from exc
            elif key == "v1":
                signatures.append(value)
        if timestamp is None or not signatures:
            raise SignatureVerificationError("Malformed signature header")
        return timestamp, signatures
