# Run the EDA notebook and manuscript

The [walkthrough](../notebooks/eda_walkthrough.ipynb) loads the committed,
synthetic [measurements CSV](../data/measurements.csv), reports incomplete cells,
and calls the EDA library for complete-case summaries and correlations. The
standalone checkout selects Python 3.15. Run these commands from the EDA checkout
root. The notebook launch adds JupyterLab to its temporary environment.

```sh
uv sync --locked --python 3.15 --extra dev
MPLBACKEND=module://matplotlib_inline.backend_inline uv run --with jupyterlab jupyter lab notebooks/eda_walkthrough.ipynb
```

When editing the notebook or EDA library, run
`uv run python scripts/refresh_notebook_binding.py` to update the source binding
and review the diff with the corresponding behavioral changes.

## Register the checkout and run the tests

Install Git and uv. The pinned Template checkout selects Python 3.14
for the registered run.
Set `EDA_CHECKOUT` to the absolute path of a clean checkout.

```sh
git clone https://github.com/docxology/template.git eda-template-runner
cd eda-template-runner
git checkout --detach 87704feae0a4490ef7dad9c931d268e8c30273c2
uv sync --locked --python 3.14
project=projects/working/template_eda_notebook
mkdir -p projects/working
git -C "$EDA_CHECKOUT" worktree add --detach "$PWD/$project" HEAD
```

From the runner root, check the correlation calculations first:

```sh
uv run --no-sync python -m pytest "$project/tests/test_correlation.py" -q
```

Run the full suite with the coverage gate from the same environment. It
includes the notebook-to-library binding and the headless analysis.

```sh
uv run --no-sync python -m pytest "$project/tests" \
  --cov="$project/src" --cov-fail-under=90
```

## Generate analysis

From the runner root, move any publication snapshot aside in the disposable
worktree and generate fresh analysis outputs.

```sh
if [ -d "$project/output" ]; then
  mv "$project/output" "$(mktemp -d)/published-output"
fi
uv run --no-sync python "$project/scripts/eda_analysis.py"
uv run --no-sync python "$project/scripts/generate_measurements_data.py"
```

The analysis reads `data/measurements.csv` and writes three real plots, a
summary CSV, and a figure registry. The separate generator writes a synthetic
sibling at `output/data/measurements_generated.csv`.

## Render and validate

Install Pandoc 3.14, matching pandoc-crossref v0.3.26b, and XeLaTeX with
the [pinned runner's TeX packages](https://github.com/docxology/template/blob/87704feae0a4490ef7dad9c931d268e8c30273c2/docs/guides/startup-and-setup.md#install-missing-tools).
Run both stages from the runner root:

```sh
uv run --no-sync python scripts/pipeline/stage_03_render.py --project "${project#projects/}"
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project "${project#projects/}"
```

The [configuration](manuscript/config.yaml) controls publication metadata and render
formats. Inspect the combined PDF in `$project/output/pdf/`, HTML at
`$project/output/web/index.html`, and the slide PDFs under
`$project/output/slides/`. Validation and provenance live in
`$project/output/reports/`.

After generating figures, run the offline link check from the staged project:

```sh
git diff --check
lychee --offline README.md STANDALONE.md AGENTS.md 'docs/**/*.md'
```
