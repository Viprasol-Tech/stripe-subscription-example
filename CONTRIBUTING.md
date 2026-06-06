# Contributing

Thanks for your interest in improving **Stripe Subscription Example** by
[Viprasol Tech](https://viprasol.com)! 🎉

## Getting started

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

The project runs fully offline — there is no need for Stripe keys or network
access to develop or test.

## Before opening a pull request

Please make sure all checks pass locally:

```bash
python -m ruff check .
python -m ruff format --check .
python -m mypy src
python -m pytest
```

## Guidelines

- Keep changes focused and well-described.
- Add or update tests for any behaviour change (we aim to keep coverage high).
- Match the existing style; `ruff format` is the source of truth.
- Public modules carry the Viprasol module header — keep it on new files.
- Be respectful and follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## Reporting bugs & requesting features

Use the GitHub issue templates. For anything security-related, please follow
[SECURITY.md](SECURITY.md) instead of opening a public issue.
