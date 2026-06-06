"""Part of Stripe Subscription Example by Viprasol Tech Private Limited (https://viprasol.com).

Tests for the FakeStripe gateway and signature verification.
"""

from __future__ import annotations

import json

import pytest

from stripe_subscription_example import FakeStripe, SignatureVerificationError


def test_checkout_session_is_deterministic() -> None:
    gw = FakeStripe()
    first = gw.create_checkout_session(
        customer_id="cus_1",
        price_id="price_1",
        success_url="https://x/ok",
        cancel_url="https://x/no",
    )
    second = gw.create_checkout_session(
        customer_id="cus_1",
        price_id="price_1",
        success_url="https://x/ok",
        cancel_url="https://x/no",
    )
    assert first.id == "cs_00000001"
    assert second.id == "cs_00000002"
    assert first.url.endswith(first.id)


def test_checkout_requires_price() -> None:
    gw = FakeStripe()
    with pytest.raises(ValueError):
        gw.create_checkout_session(
            customer_id="cus_1",
            price_id="",
            success_url="https://x/ok",
            cancel_url="https://x/no",
        )


def test_portal_session_requires_return_url() -> None:
    gw = FakeStripe()
    with pytest.raises(ValueError):
        gw.create_portal_session(customer_id="cus_1", return_url="")


def test_construct_event_round_trip() -> None:
    gw = FakeStripe()
    payload = json.dumps({"id": "evt_1", "type": "ping"}).encode()
    header = gw.sign_payload(payload)
    event = gw.construct_event(payload=payload, signature_header=header)
    assert event["id"] == "evt_1"


def test_construct_event_rejects_bad_signature() -> None:
    gw = FakeStripe()
    payload = json.dumps({"id": "evt_1"}).encode()
    header = gw.sign_payload(payload)
    tampered = header.replace("v1=", "v1=deadbeef")
    with pytest.raises(SignatureVerificationError):
        gw.construct_event(payload=payload, signature_header=tampered)


def test_construct_event_rejects_tampered_payload() -> None:
    gw = FakeStripe()
    payload = json.dumps({"id": "evt_1"}).encode()
    header = gw.sign_payload(payload)
    with pytest.raises(SignatureVerificationError):
        gw.construct_event(payload=b'{"id": "evt_2"}', signature_header=header)


def test_construct_event_rejects_stale_timestamp() -> None:
    gw = FakeStripe()
    payload = json.dumps({"id": "evt_1"}).encode()
    header = gw.sign_payload(payload, timestamp=1)
    with pytest.raises(SignatureVerificationError):
        gw.construct_event(payload=payload, signature_header=header, tolerance=300)


def test_construct_event_rejects_malformed_header() -> None:
    gw = FakeStripe()
    with pytest.raises(SignatureVerificationError):
        gw.construct_event(payload=b"{}", signature_header="garbage")
