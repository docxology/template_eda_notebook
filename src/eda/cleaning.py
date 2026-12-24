"""Compatibility shim for :mod:`template_eda_notebook.eda.cleaning`."""

from __future__ import annotations

from template_eda_notebook.eda.cleaning import (
    CleaningReport,
    clean_dataset,
    normalize_numeric,
)

__all__ = ["CleaningReport", "clean_dataset", "normalize_numeric"]
