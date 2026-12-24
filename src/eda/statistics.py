"""Compatibility shim for :mod:`template_eda_notebook.eda.statistics`."""

from __future__ import annotations

from template_eda_notebook.eda.statistics import (
    ColumnSummary,
    group_means,
    summary_statistics,
)

__all__ = ["ColumnSummary", "group_means", "summary_statistics"]
