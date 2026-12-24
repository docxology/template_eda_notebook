"""Compatibility shim for :mod:`template_eda_notebook.eda.notebook_binding`."""

from __future__ import annotations

from template_eda_notebook.eda.notebook_binding import (
    SCHEMA_VERSION,
    build_binding_receipt,
    notebook_code_digest,
    source_digest,
    validate_binding,
)

__all__ = [
    "SCHEMA_VERSION",
    "build_binding_receipt",
    "notebook_code_digest",
    "source_digest",
    "validate_binding",
]
