# `template_eda_notebook/src/eda/` (legacy compatibility shim)

This subpackage exists only for backwards compatibility with ``import eda``.
Every module re-exports the canonical implementation in
[`../template_eda_notebook/eda/`](../template_eda_notebook/eda/README.md); no
EDA logic lives here.

## Files

| File | Role |
| --- | --- |
| `__init__.py` | Re-exports the canonical `template_eda_notebook.eda` surface. |
| `dataset.py`, `cleaning.py`, `statistics.py`, `correlation.py`, `figures.py`, `generate.py`, `notebook_binding.py` | Pure re-export shims for their canonical counterparts. |

Do not add logic here. New code should import `template_eda_notebook.eda`.

## See Also

- [`../README.md`](../README.md) - project source overview
- [`../AGENTS.md`](../AGENTS.md) - source-layer editing rules
