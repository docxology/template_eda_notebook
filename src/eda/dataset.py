"""Compatibility shim for :mod:`template_eda_notebook.eda.dataset`."""

from __future__ import annotations

from template_eda_notebook.eda.dataset import (
    DatasetSchema,
    default_dataset_path,
    load_dataset,
    numeric_columns,
)

__all__ = ["DatasetSchema", "default_dataset_path", "load_dataset", "numeric_columns"]
