<p align="center"><img src="docs/assets/logo.png" width="120"></p>

# Stripe Subscription Example

> A production-shaped FastAPI starter for Stripe subscriptions — Checkout, the Customer Portal, and lifecycle webhooks — that runs and tests **fully offline**.

*Built and maintained by [Viprasol Tech](https://viprasol.com) — Fintech Experts. Full-Stack Builders.*

[![CI](https://img.shields.io/github/actions/workflow/status/Viprasol-Tech/stripe-subscription-example/ci.yml?branch=main&style=flat-square)](https://github.com/Viprasol-Tech/stripe-subscription-example/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue?style=flat-square)](https://www.python.org/)
[![Ruff](https://img.shields.io/badge/lint-ruff-261230?style=flat-square)](https://github.com/astral-sh/ruff)
[![Telegram](https://img.shields.io/badge/Telegram-help-26A5E4?style=flat-square&logo=telegram)](https://t.me/viprasol_help)
[![Stars](https://img.shields.io/github/stars/Viprasol-Tech/stripe-subscription-example?style=flat-square)](https://github.com/Viprasol-Tech/stripe-subscription-example/stargazers)

---

## ✨ Features

- 💳 **Checkout Sessions** — one endpoint to start a subscription.
- 🧾 **Customer Portal** — let customers manage billing themselves.
- 🔔 **Lifecycle webhooks** — `subscription.created/updated/deleted`, `invoice.paid/payment_failed`.
- 🔐 **Signature verification** — HMAC-SHA256 timestamped scheme, just like Stripe.
- ♻️ **Idempotency** — re-delivered events are acknowledged, never re-applied.
- 🧩 **`StripeGateway` ABC** — clean seam between your app and Stripe.
- 🧪 **Deterministic `FakeStripe`** — no network, no keys, reproducible ids.
- 🗃️ **In-memory subscription store** — reflects exactly what the webhooks say.
- ⚡ **FastAPI + Pydantic** — typed requests, automatic OpenAPI docs.
- ✅ **24 offline tests** — `TestClient`, zero external calls.
- 🛠️ **Strict tooling** — ruff, mypy `--strict`, pytest, CI matrix.
- 🐳 **Docker-first** — `docker compose up` and you are running.

## 🚀 Quickstart

### Docker (recommended)

```bash
git clone https://github.com/Viprasol-Tech/stripe-subscription-example.git
cd stripe-subscription-example
docker compose up --build
# API on http://localhost:8000  ·  docs on http://localhost:8000/docs
```

### Local Python

```bash
python -m pip install -e ".[dev]"
python examples/demo.py                       # offline end-to-end demo
uvicorn stripe_subscription_example.app:create_app --factory --reload
```

### Run the checks

```bash
python -m ruff check . && python -m ruff format --check .
python -m mypy src && python -m pytest
```

## 🧠 Usage

```python
from stripe_subscription_example import FakeStripe, SubscriptionStore, create_app

app = create_app(gateway=FakeStripe(), store=SubscriptionStore())
# Swap FakeStripe for a real StripeGateway implementation in production.
```

| Endpoint | Purpose |
| --- | --- |
| `POST /checkout-session` | Create a subscription Checkout Session |
| `POST /portal-session` | Open the Customer Portal |
| `POST /webhook` | Receive signed lifecycle events |
| `GET /subscriptions/{customer_id}` | Inspect stored subscription state |
| `GET /healthz` | Liveness probe |

## 🗺️ Roadmap

- [x] Checkout + Customer Portal endpoints
- [x] Lifecycle webhooks with signature verification + idempotency
- [x] Deterministic offline fake + 24 tests
- [ ] Real `stripe` SDK gateway implementation
- [ ] Pluggable persistent store (SQLAlchemy)
- [ ] Proration & plan-change examples

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) and our
[Code of Conduct](CODE_OF_CONDUCT.md) before opening a PR.

## 📬 Contact — Viprasol Tech Private Limited

- 🌐 Website: [viprasol.com](https://viprasol.com)
- ✉️ Email: [support@viprasol.com](mailto:support@viprasol.com)
- 💬 Telegram: [t.me/viprasol_help](https://t.me/viprasol_help) · 📱 WhatsApp: +91 96336 52112
- 🐙 GitHub: [@Viprasol-Tech](https://github.com/Viprasol-Tech) · 💼 [LinkedIn](https://www.linkedin.com/in/viprasol/) · 𝕏 [@viprasol](https://twitter.com/viprasol)

> *Viprasol Tech — fintech software, algorithmic trading systems, MT4/MT5 bots, AI voice agents, and B2B SaaS. Need a custom build? [Get in touch](mailto:support@viprasol.com).*

## 📄 License

Released under the [MIT License](LICENSE). © 2025 Viprasol Tech Private Limited.
