# Testing

The test suite is part of the tracked source and should run offline with real files or deterministic fixtures.

```bash
uv sync --locked --extra dev --python 3.14
uv run pytest tests/ --cov=src --cov-fail-under=90
```

## Related gates

```bash
uv run python -c "import template_eda_notebook as p; print(p.__version__)"
```

See [../verification.md](../verification.md) for expected scope and
[../manuscript/README.md](../manuscript/README.md) for manuscript checks.
