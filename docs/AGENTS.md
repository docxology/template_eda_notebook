# docs/ — Agent-Facing Documentation Hub

## Overview

Technical guide for the `docs/` directory of the standalone
`template_eda_notebook` exemplar.

## File Inventory

| File | Purpose |
|---|---|
| `README.md` | Quick navigation and audience-targeted entry points |
| `AGENTS.md` | This index — technical overview of `docs/` |
| `agent_instructions.md` | Behavioral constraints for AI agents (read first) |
| `architecture.md` | Thin orchestrator flow: layers, dependencies, forbidden patterns |
| `testing_philosophy.md` | Zero-mock policy; coverage mechanics; class inventory |
| `faq.md` | Frequently asked questions about architecture, testing, manuscripts |
| `troubleshooting.md` | Symptom-driven recipes for common failures |
| `quickstart.md` | 5-minute first-run walkthrough |
| `output_conventions.md` | `output/` layout and regeneration |
| `output_inventory.md` | Producer/stage graph for pipeline artifacts |
| `forking_guide.md` | Fork workflow and standalone verification |
| `rendering_pipeline.md` | Manuscript → PDF flow; config.yaml controls |
| `style_guide.md` | Code-style rules for the EDA library |
| `syntax_guide.md` | Markdown links, citation syntax, figure label registry |

## Key Conventions

**Read-first protocol**: read `agent_instructions.md` before modifying any
project file. The most common errors are introducing mocks, putting analysis
logic in notebook cells or scripts, and importing `infrastructure.*` into
`src/eda/`.

**Architecture isolation.** The EDA library in `src/eda/` loads the input CSV
and exposes pure data transforms and plot-ready data. Code in `scripts/` renders
plots and writes generated artifacts. Notebook cells call the library.
`scripts/`, `notebooks/`, and `tests/` depend on `src/`. The library depends on
NumPy and pandas and stays free of `infrastructure.*` imports.

**Zero-mock enforcement**: no `unittest.mock`, `MagicMock`, `@patch`, or
`create_autospec` anywhere in `tests/`. Mock tests can pass even when the real
computation is wrong — they test call signatures, not results.

## Verification Commands

Use the [pinned quickstart](quickstart.md#register-the-checkout-and-run-the-tests)
to register the standalone checkout at `projects/working/template_eda_notebook/`
in the Template runner and run the suite with the 90% coverage gate.

Run the policy checks from the EDA checkout root.

```bash
# No mocks in tests/
grep -r "unittest.mock\|MagicMock\|@patch\|create_autospec" tests/

# src/ has no infrastructure imports
grep -rnE "^(from|import) infrastructure" src/
```

Each search should return no matches.

## REQUIRED vs AESTHETIC

| Path | Status | Enforcing gate / source of truth |
|------|--------|---------------------------------|
| `src/eda/*.py` | REQUIRED | Coverage gate; the matching `tests/test_*.py` |
| `src/__init__.py` | REQUIRED | Public re-export surface; `tests/test_notebook.py` checks the notebook binds to it |
| `src/project_paths.py` | REQUIRED | Output dir helpers; `tests/test_project_paths.py` |
| `data/measurements.csv` | REQUIRED | The dataset the library loads; every statistic derives from it |
| `tests/` (all `test_*.py`) | REQUIRED | 90% coverage gate (per-project and root pipeline) |
| `tests/conftest.py` | REQUIRED | Pins `MPLBACKEND=Agg` + `src/` `sys.path` |
| `scripts/eda_analysis.py` | REQUIRED | Pipeline analysis entry point; writes figures + summary CSV |
| `scripts/generate_measurements_data.py` | AESTHETIC (discovered by stage 02) | Regenerates a deterministic sibling of the shipped CSV under `output/data/` |
| `notebooks/eda_walkthrough.ipynb` | REQUIRED (exemplar) | The archetype this template demonstrates; `tests/test_notebook.py` |
| `docs/manuscript/config.yaml` | REQUIRED | Loaded by `infrastructure.rendering`; pipeline aborts without it |
| `docs/manuscript/*.md` | REQUIRED | Pandoc reads these during the PDF stage |
| `docs/manuscript/references.bib` | REQUIRED | Pandoc citeproc reads it |
| `docs/manuscript/preamble.md` | REQUIRED | Injected at PDF compile |
| `docs/manuscript/SYNTAX.md`, `config.yaml.example`, `AGENTS.md` | AESTHETIC | Authoring/agent guides; pipeline never reads them |
| `docs/*.md` | AESTHETIC | Agent + human documentation |
| `src/STYLE.md`, `tests/PATTERNS.md`, `scripts/CONVENTIONS.md` | AESTHETIC | Per-subdir conventions |
| `pyproject.toml` | REQUIRED | Coverage gate config, pytest options, dependencies |
| `.gitignore` | REQUIRED | Public-repo confidentiality invariant |

"AESTHETIC" does NOT mean throwaway — drift in an aesthetic file silently
misleads future contributors; it just means no pre-commit hook catches it.

## Cross-References

- [`README.md`](README.md) — Quick reference.
- [`../AGENTS.md`](../AGENTS.md) — Project-level documentation.
- [`../pyproject.toml`](../pyproject.toml) — Coverage gate settings.
- [`../tests/conftest.py`](../tests/conftest.py) — `sys.path` setup and `MPLBACKEND=Agg`.
- [`manuscript/AGENTS.md`](manuscript/AGENTS.md) — Manuscript directory rules.
