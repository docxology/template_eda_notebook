"""Compatibility shim for :mod:`template_eda_notebook.eda.generate`."""

from __future__ import annotations

from template_eda_notebook.eda.generate import (
    DEFAULT_N_ROWS,
    DEFAULT_SEED,
    GROUPS,
    generate_measurements,
)

__all__ = ["DEFAULT_N_ROWS", "DEFAULT_SEED", "GROUPS", "generate_measurements"]
