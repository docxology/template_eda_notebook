# Getting started

A computational-notebook exemplar whose interactive EDA walkthrough imports a small, fully-tested library instead of carrying logic in notebook cells.

## Setup

```bash
uv sync --locked --extra dev --python 3.14
```

## First checks

```bash
uv run pytest tests/ --cov=src --cov-fail-under=90
```

Read [../verification.md](../verification.md) for every gate and what it proves, [../repository-standard.md](../repository-standard.md) for the repository contract, and the [documentation index](../documentation-index.md) for all documents.
