# `template_eda_notebook` — Manuscript

The manuscript for the exploratory-data-analysis exemplar. It describes the EDA
workflow in prose and references the figures and summary table produced by the
thin analysis script — every claim traces to a tested function in `src/template_eda_notebook/eda/`.

## Manuscript Structure

This directory is `docs/manuscript/` in the standalone checkout and
`manuscript/` under the source project in Template. Template renders the
following inputs into the publication:

- `00_abstract.md`: Abstract — the EDA archetype and the headline finding.
- `01_introduction.md`: Why EDA; the notebook -> tested src extraction idea.
- `02_methodology.md`: Dataset, cleaning, statistics, correlation, figure data.
- `03_results.md`: The EDA figures and the summary-statistics table.
- `04_conclusion.md`: What the workflow guarantees.
- `05_experimental_setup.md`: Dataset schema, environment, reproduction commands.
- `06_reproducibility.md`: Artifact inventory and regeneration commands.
- `07_scope_and_related_work.md`: Scope limits and related EDA literature.
- `99_references.md`: References heading and bibliography placement.
- `config.yaml`, `preamble.md`, and `references.bib`: Render configuration, LaTeX preamble, and bibliography.

## Architecture

```mermaid
graph TD
    classDef project fill:#e1f5fe,stroke:#0277bd,stroke-width:2px;
    classDef infra fill:#f5f5f5,stroke:#333,stroke-width:2px;

    Script["scripts/eda_analysis.py"]:::project
    Lib["src/template_eda_notebook/eda/*"]:::project
    Manuscript["Authored Markdown"]:::project
    Rendering["infrastructure.rendering"]:::infra

    Script -->|calls| Lib
    Script -->|writes figures + CSV| Out["output/figures + output/data"]:::project
    Manuscript -->|references| Out
    Manuscript -->|compiled by| Rendering
    Rendering -->|produces| PDF["output/.../pdf/...combined.pdf"]:::project
```

## Quick start

From the [prepared standalone checkout](../../README.md#standalone-project-commands),
run `.venv/bin/python scripts/eda_analysis.py` to regenerate figures and summary
statistics. Follow the [standalone render procedure](../rendering_pipeline.md#standalone-checkout)
for the full Template render and validation. The standalone [export metadata](../../.template-export.json)
records the exact Template source revision. In the Template checkout, the
project selector for the canonical source manuscript is
`templates/template_eda_notebook`, and Stage 03 renders the manuscript before
Stage 04 validates its outputs.

The [claim ledger](../../data/claim_ledger.yaml) lists the fixture and analysis
values cited in the manuscript. The `source` strings identify upstream
Template locations and symbols. Follow `artifact_path` from the standalone
checkout root to inspect the referenced file. The
[pinned evidence collector](https://github.com/docxology/template/blob/5f6566160ed5787b91a20fab984d31ce1366a8ee/infrastructure/validation/evidence_registry_collectors.py#L259-L307)
uses the ledger's `claims` list, retains `source_tier` as a category for the
source, and uses `freshness` to flag stale or retired entries. The collector
does not require a ledger-level schema version. Verify the values from the
[fixture](../../data/measurements.csv), the [local analysis](../api/README.md#local-commands)
and [results section](03_results.md). See the [output inventory](../output_inventory.md)
for separately recorded validation, render provenance and release evidence.

## AI Agent Directives

If you are an AI agent operating in this repository, read [`AGENTS.md`](AGENTS.md)
before editing — it defines the zero-mock testing constraints and the
figure protocol.

## See also

- [`SYNTAX.md`](SYNTAX.md) — Pandoc citation / cross-reference conventions.
- [Template manuscript semantics](https://github.com/docxology/template/blob/5f6566160ed5787b91a20fab984d31ce1366a8ee/docs/guides/manuscript-semantics.md) — Repository-wide manuscript semantics.
- [Template project roster](https://github.com/docxology/template/blob/5f6566160ed5787b91a20fab984d31ce1366a8ee/projects/AGENTS.md#permanent-canonical-exemplars) — public exemplar roster.
