# Troubleshooting

Symptom-driven recipes for the most common breakage modes when running this
project.

## Edited `data/measurements.csv` or `docs/manuscript/config.yaml` but the figures/PDF didn't change

**Cause.** The analysis stage was skipped, or only the render stage ran (it does
not re-execute `eda_analysis.py`).

**Fix.** Run analysis first, then render from the pinned runner root with
`project` set as in the [quickstart](quickstart.md). The dataset section in the
manuscript configuration documents the input. The notebook and analysis code
select the CSV and its schema.

```bash
uv run --no-sync python "$project/scripts/eda_analysis.py"
uv run --no-sync python scripts/pipeline/stage_03_render.py --project "${project#projects/}"
```

Or re-run the full pipeline:

```bash
uv run --no-sync python scripts/runner/execute_pipeline.py --project "${project#projects/}" --mode core
```

## `FileNotFoundError: dataset CSV not found`

**Cause.** `data/measurements.csv` is missing or was renamed.

**Fix.** Restore the shipped CSV for the default analysis. To load a different
CSV in a fork, supply the path and schema as shown in the [fork guide](forking_guide.md#1-open-a-csv-with-your-column-names).

## `Figure ???` in the rendered PDF

**Cause.** The Pandoc-crossref `[@fig:label]` reference does not match any
`{#fig:label}` anchor, or the figure was not generated before compilation.

**Fix.**

1. Verify `docs/manuscript/03_results.md` contains the image with the correct anchor:
   ```markdown
   ![Caption.](../../output/figures/correlation_heatmap.png){#fig:correlation_heatmap}
   ```
2. Verify the prose reference uses the same label: `See [@fig:correlation_heatmap].`
3. Re-run the analysis and render stages.

## Analysis script aborts with a Python error

**Fix.**

1. Re-run with the full traceback visible:
   ```bash
   uv run --no-sync python "$project/scripts/eda_analysis.py" 2>&1 | tee /tmp/analysis.log
   ```
2. Check the output directory exists and is writable.
3. Validate `docs/manuscript/config.yaml`:
   ```bash
   uv run --no-sync python -c 'import sys, yaml; yaml.safe_load(open(sys.argv[1]))' "$project/docs/manuscript/config.yaml"
   ```

## `output/figures/` is empty after running the script

**Cause.** The script set the matplotlib backend after importing pyplot, or it
errored before saving.

**Fix.** Ensure `os.environ.setdefault("MPLBACKEND", "Agg")` runs **before** the
first `import matplotlib.pyplot`, and run with `uv run` from the repository root.

## `uv` command not found

Use the checksum-verified installer or install uv through Homebrew on macOS.
[Installation instructions](https://github.com/docxology/template/blob/main/docs/operational/build/dependency-management.md#installing-uv)

## Coverage gate fails (under 90%)

**Fix.**

1. Find which lines are uncovered:
   ```bash
   uv run --no-sync python -m pytest "$project/tests" \
       --cov="$project/src" --cov-report=term-missing -v
   ```
2. Add tests covering the missing branches.
3. Re-run until coverage ≥ 90% and all tests pass.

## `test_notebook.py` fails

**Cause.** A notebook cell imports a name not exported by `src.__all__`, or a
cell defines its own `def`/`class`.

**Fix.** Export the name from `src/__init__.py`, or move the cell's logic into a
tested `src/eda/` function and call it from the cell.

## Tests report PASSED but ran 0 tests / 0.0% coverage

**Symptom:** the aggregate runner prints `✓ PASSED (0/0 tests, 0.0% coverage)`
and exits 0.

**Cause:** the runner resolved an interpreter from a `.venv` made by `uv venv`
without `uv sync`, so `pytest` is absent and collects nothing. **A green exit
with zero collected tests is not a pass.**

**Fix.** Run the canonical per-project gate directly and confirm collected > 0
AND coverage ≥ 90%:

```bash
uv run --no-sync python -m pytest "$project/tests" \
  --cov="$project/src" --cov-fail-under=90
```

## YAML parse error in `docs/manuscript/config.yaml`

**Common mistakes:** tabs instead of spaces, trailing commas, unclosed quotes.

**Fix.** Validate before running:

```bash
uv run --no-sync python -c 'import sys, yaml; yaml.safe_load(open(sys.argv[1]))' "$project/docs/manuscript/config.yaml"
```

## See also

- [`output_conventions.md`](output_conventions.md) — output directory layout and regeneration rules.
- [`rendering_pipeline.md`](rendering_pipeline.md) — the pipeline phases and config controls.
- [`syntax_guide.md`](syntax_guide.md) — manuscript cross-reference syntax.
- [`quickstart.md`](quickstart.md) — basic run commands.
- [`faq.md`](faq.md) — frequently asked questions.
