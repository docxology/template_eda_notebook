# Rendering Pipeline: Manuscript → PDF

Template renders the manuscript under `manuscript/` in the bundled exemplar
and under `docs/manuscript/` in the standalone export. Use the workflow below
that matches the source you want to render.

## Prerequisite: Mermaid diagrams need `chrome-headless-shell`

Several docs and manuscript sections embed ```mermaid``` blocks. Any block that
reaches the **combined PDF** is rasterised by `mmdc` (mermaid-cli), which drives
a **pinned** `chrome-headless-shell` via Puppeteer. If that Chrome build is
absent from `~/.cache/puppeteer/`, the combined-PDF step fails with:

```
mmdc failed for inline_mermaid_0001_...: Could not find Chrome (ver. X)
```

Install it once (CI provisions it automatically; a fresh local clone does not):

```bash
npx --yes puppeteer browsers install chrome-headless-shell
```

Per-section slide PDFs do **not** invoke `mmdc`, so "slides render but the
combined PDF fails" is the signature of this missing dependency.

## Standalone checkout

Use a disposable Template checkout at the source revision recorded in the
standalone [export metadata](../.template-export.json). Install the pinned
Template checkout's dependencies with `uv sync --locked` and prepare
[Pandoc, pandoc-crossref and XeLaTeX](https://github.com/docxology/template/blob/5f6566160ed5787b91a20fab984d31ce1366a8ee/docs/guides/startup-and-setup.md).
The standalone export has its own project runtime. Install that runtime in
the isolated project copy using the [standalone SDK setup](../README.md#standalone-project-commands)
before running analysis. Use the genuine SDK wheel matching the standalone
project's declared version. Template's runtime runs the render and validation
stages.

From the pinned Template root, set `EDA_CHECKOUT` to the absolute path of the
standalone Git checkout at the revision you want to render. Use a fresh
`working/template_eda_notebook` slot. This copies the selected committed source,
including `docs/manuscript/` and the shipped measurements CSV.

```bash
EDA_REVISION=$(git -C "$EDA_CHECKOUT" rev-parse HEAD)
EDA_RENDER_PROJECT=projects/working/template_eda_notebook
git clone --no-local --no-checkout -- "$EDA_CHECKOUT" "$EDA_RENDER_PROJECT"
git -C "$EDA_RENDER_PROJECT" checkout --detach "$EDA_REVISION"
```

After preparing the standalone runtime in that copy, run these commands from
the pinned Template root. The analysis writes the figures, registry and summary
CSV used by the render. Run the notebook command in the project copy as well
when you need fresh notebook evidence.

```bash
(cd "$EDA_RENDER_PROJECT" && .venv/bin/python scripts/eda_analysis.py)
export TEMPLATE_SKIP_LINK_SYNC=1
export SOURCE_DATE_EPOCH=$(git -C "$EDA_RENDER_PROJECT" show -s --format=%ct HEAD)
.venv/bin/python -B scripts/pipeline/stage_03_render.py --project working/template_eda_notebook --skip-manuscript-hydration
.venv/bin/python -B scripts/pipeline/stage_04_validate.py --project working/template_eda_notebook
```

The standalone manuscript has static authored inputs and uses already
prepared figures, so Stage 03 skips variable hydration. Check the combined
PDF, web and slide outputs under the project copy's `output/`, along with its
validation report and rendered provenance.

## Bundled Template project

Run from the Template monorepo root. The selector
`templates/template_eda_notebook` renders the manuscript bundled at that
Template revision.

### 1. Analysis

**Script**: `scripts/eda_analysis.py` (from the repository root)

```bash
uv run python projects/templates/template_eda_notebook/scripts/eda_analysis.py
```

**Inputs**: `data/measurements.csv` + the tested functions in `src/template_eda_notebook/eda/`.

**Outputs**:

| File | Location | Content |
|---|---|---|
| `height_histogram.png` | `output/figures/` | Height distribution |
| `correlation_heatmap.png` | `output/figures/` | Feature correlation heatmap |
| `group_counts.png` | `output/figures/` | Rows per group |
| `figure_registry.json` | `output/figures/` | Labels, filenames, captions, and qualified generators for all three PNGs |
| `summary_statistics.csv` | `output/data/` | Per-column descriptive statistics |

### 2. PDF render

**Script**: `scripts/pipeline/stage_03_render.py` (at the repository root, **not** inside
`projects/`)

```bash
uv run python scripts/pipeline/stage_03_render.py --project templates/template_eda_notebook
```

**Inputs**: the manuscript Markdown, configuration, preamble and bibliography,
plus the generated figures and their registry. The standalone export keeps
the manuscript under [`docs/manuscript/`](manuscript/README.md). Rerun the
[local analysis command](api/README.md#local-commands) before rendering to
regenerate alternate text from the plotted data.

**Infrastructure modules involved**:

| Module | Role |
|---|---|
| `infrastructure/rendering/pdf_renderer.py` | Orchestrates Pandoc → XeLaTeX |
| `infrastructure/rendering/manuscript_discovery.py` | Discovers and orders manuscript section files |
| `infrastructure/core/config/loader.py` | Reads `manuscript/config.yaml` for title, authors, metadata |

**Outputs**: a combined publication PDF, per-section Beamer slides, and HTML
versions of each section, all under `output/`.

### 3. Validate and copy deliverables

**Script**: `scripts/pipeline/stage_05_copy.py` (at the repository root)

```bash
uv run python scripts/pipeline/stage_04_validate.py --project templates/template_eda_notebook
uv run python scripts/pipeline/stage_05_copy.py --project templates/template_eda_notebook
```

**Output**: final PDF and figures copied to the repo-level
`output/templates/template_eda_notebook/` tree (used by CI artifact upload).

## config.yaml Controls

| YAML Key | Controls | Consumed by |
|---|---|---|
| `paper.title` | PDF title page and page headers | `infrastructure/core/config/loader.py` → `pdf_renderer.py` |
| `paper.version` | Title page version | `pdf_renderer.py` |
| `authors[*]` | Author list on the title page | `pdf_renderer.py` |
| `publication.doi` | DOI on the title page and citations | `pdf_renderer.py` |
| `keywords` | Keyword metadata | `pdf_renderer.py` |
| `render.formats.*` | Which output formats are produced | `infrastructure/rendering/config.py` |

## Troubleshooting

### Missing figure in PDF

**Cause**: the analysis script did not generate one or more figures.

```bash
ls projects/templates/template_eda_notebook/output/figures/*.png
uv run python projects/templates/template_eda_notebook/scripts/eda_analysis.py
```

### BibTeX citation error / PDF fails to compile

**Cause**: malformed entry in `manuscript/references.bib`. Check the LaTeX log
under `output/pdf/` for the specific error.

### Slides not generated

**Cause**: `scripts/pipeline/stage_03_render.py` needs Pandoc with Beamer support.

```bash
pandoc --version
```
