# Security Policy

## Supported versions

| Version | Supported |
| ------- | --------- |
| 0.1.x   | ✅        |

## Reporting a vulnerability

If you discover a security vulnerability, please **do not** open a public issue.

Instead, email **[support@viprasol.com](mailto:support@viprasol.com)** with:

- a description of the issue and its impact,
- steps to reproduce, and
- any suggested remediation.

We aim to acknowledge reports within **3 business days** and to provide a
remediation timeline after triage. Responsible disclosure is greatly
appreciated, and we are happy to credit reporters once a fix ships.

## Scope note

This repository is an **example/starter**. The bundled `FakeStripe` gateway is
for offline development only and must never be used to handle real payments.
Webhook signature verification and idempotency are implemented to mirror
Stripe's production semantics — review and harden them for your own deployment.
