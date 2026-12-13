# Contributing to Deprecify

Thanks for helping! Deprecify is early, so issues and small pull requests are the most useful contributions right now.

## Set up

```bash
git clone https://github.com/Deprecify-Labs/deprecify.git
cd deprecify
uv sync
uv run pytest
```

Optional but recommended (lint, formatting and secret scanning on every commit):

```bash
uv tool install pre-commit
pre-commit install
```

## Add a new API

Deprecify recognises API SDKs listed in [`src/deprecify/known_apis.py`](src/deprecify/known_apis.py). To add one, append a `KnownApi(...)` line with the provider name, the PyPI package and its import name, and add a test in `tests/test_python_scanner.py`.

## Before opening a pull request

```bash
uv run ruff check .
uv run ruff format .
uv run pytest
```

Never commit API keys or tokens. Keep secrets in a local `.env` file, which is git-ignored.
