# `template_eda_notebook/src/eda/` - legacy compatibility shim

## Purpose

This subpackage preserves the historical ``import eda`` surface for downstream
callers. It contains no implementation: every module re-exports the canonical
code in `src/template_eda_notebook/eda/`.

## Rules

- Never add behaviour here; update the canonical package and re-export.
- Keep the shim import-only so the legacy and canonical surfaces cannot
  diverge.

## See Also

- [`README.md`](README.md) - quick reference
- [`../AGENTS.md`](../AGENTS.md) - source-layer contract
