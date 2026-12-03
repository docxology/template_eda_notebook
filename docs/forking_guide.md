# Forking Guide — template_eda_notebook

> A 5-minute walkthrough for copying this exemplar into a new EDA project. The
> point is to make every decision explicit: what's required vs aesthetic, what's
> enforced vs convention, and what you'll hit friction on.

## Start a fork

Fork this repository, then register a clean checkout in the [pinned runner](quickstart.md).
Set `project=projects/working/my-eda-project` with your own slug before adding
the worktree. Keep that variable for the tests, analysis and render commands.

## What you're forking

A **computational-notebook skeleton**: pure-data `src/eda/`, a thin analysis
script, real-data `tests/`, a walkthrough notebook, and a manuscript. The
included measurements dataset and three figures are throwaway scaffolding for
the **transferable pattern**: explore in a cell, then extract any computation
that matters into a tested `src/eda/` function. Your fork should preserve that
discipline regardless of the dataset you swap in.

## REQUIRED vs AESTHETIC

The full inventory lives in [`AGENTS.md`](AGENTS.md); the short version:

| Class | Examples | Action |
|---|---|---|
| REQUIRED — pipeline gate | `src/eda/*.py`, `src/__init__.py`, `data/measurements.csv`, all `tests/test_*.py`, `pyproject.toml`, `docs/manuscript/config.yaml`, `docs/manuscript/*.md`, `docs/manuscript/references.bib`, `docs/manuscript/preamble.md` | Keep them; the 90% coverage gate + LaTeX render depend on them |
| REQUIRED — orchestration | `scripts/eda_analysis.py`, `notebooks/eda_walkthrough.ipynb` | The analysis entry point and the archetype this template demonstrates |
| AESTHETIC | `docs/*.md`, `*/STYLE.md`, `*/PATTERNS.md`, `*/CONVENTIONS.md`, `*/AGENTS.md`, `*/README.md` | Review and update them when code changes |

## Concrete first steps after fork

### 1. Open a CSV with your column names

From the fork's notebook or Python environment, pass your CSV path and schema
to `load_dataset()`. Pass the same schema to the functions that use column
roles. This example expects `sample_id`, `cohort`, and `response` in `data/fork.csv`.

```python
from src import DatasetSchema, clean_dataset, group_means, load_dataset

schema = DatasetSchema(id_column="sample_id", group_column="cohort", numeric_columns=("response",))
raw = load_dataset("data/fork.csv", schema=schema)
cleaned, report = clean_dataset(raw, schema=schema)
print(report)
print(group_means(cleaned, schema=schema))
```

The manuscript configuration's `project_config.dataset` documents the dataset
for readers. To carry your analysis into the manuscript, update the notebook's
and analysis script's loader calls, adapt the plot columns and figure descriptions,
and update the manuscript to describe your data and results.

### 2. Extend the EDA library

Add transforms to `src/eda/` (loading, cleaning, statistics, correlation, figure
data). Each is a pure function returning data — never plot or write files inside
`src/eda/`. Re-export new public functions from `src/eda/__init__.py` and
`src/__init__.py`.

### 3. Update the test suite

`tests/` enforces the [Zero-Mock Policy](testing_philosophy.md): real CSV / real
frames / `tmp_path`, no `unittest.mock` / `MagicMock` / `@patch`. Choose inputs
so the expected statistic is exact. Keep `tests/test_notebook.py` passing — it
verifies the notebook binds to your public surface and carries no logic in cells.

### 4. Update the notebook and script

Point the notebook cells and `scripts/eda_analysis.py` at your new functions.
The notebook calls the library. The script plots the returned data and writes to
`output/`. From the fork root, refresh the notebook binding with
`uv run --no-sync python scripts/refresh_notebook_binding.py`.

### 5. Verify the standalone fork

Before pushing, run the quickstart's coverage check from the pinned Template
checkout. Set `project` to your registered fork's `projects/working/<fork-name>`
directory so the command checks your fork's `tests/` and `src/`.
[Register the checkout and run the tests](quickstart.md#register-the-checkout-and-run-the-tests)

## Common friction points (and fixes)

| Symptom | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: src` | Running a script from inside `src/` | `cd` to the repo root and use the full `projects/.../scripts/eda_analysis.py` path |
| `FileNotFoundError: dataset CSV not found` | The selected CSV is missing | Restore the default fixture or pass the CSV path and schema as shown above |
| `test_notebook.py` fails on imports | A cell imports a name not in `src.__all__` | Export the name from `src/__init__.py` or remove the import |
| `MPLBACKEND` / display errors | Script imports pyplot before setting Agg | Set `os.environ.setdefault("MPLBACKEND", "Agg")` before importing pyplot |
| Stale `*.egg-info/` after rename | editable install under the old name | `rm -rf src/*.egg-info/`; `.gitignore` already covers future occurrences |

## See also

- [`AGENTS.md`](AGENTS.md) — full doc inventory and reading order.
- [`agent_instructions.md`](agent_instructions.md) — hard rules.
- [`architecture.md`](architecture.md) — module boundaries.
- [`testing_philosophy.md`](testing_philosophy.md) — zero-mock standard.
- [`output_inventory.md`](output_inventory.md) — producer/stage graph.
- [`troubleshooting.md`](troubleshooting.md) — symptom-driven fixes.
