# Output Inventory — template_eda_notebook

The pipeline writes working copies under `output/`. The standalone tree also
retains a tracked output snapshot and an append-only publication ledger.
Keep historical release evidence separate when regenerating working outputs.
Paths below are relative to the standalone project root.

## File Inventory

| File | Role | Producer |
|---|---|---|
| `output/figures/height_histogram.png` | Height distribution | `scripts/eda_analysis.py` using `histogram_data()` |
| `output/figures/correlation_heatmap.png` | Feature correlation heatmap | `scripts/eda_analysis.py` using `correlation_heatmap_data()` |
| `output/figures/group_counts.png` | Rows per group | `scripts/eda_analysis.py` using `group_count_data()` |
| `output/figures/figure_registry.json` | Figure names, captions, alternate text and producers | `scripts/eda_analysis.py` |
| `output/data/summary_statistics.csv` | Per-column descriptive statistics | `scripts/eda_analysis.py` using `summary_statistics()` |
| `output/pdf/*combined.pdf` | Working combined manuscript PDF | Template Stage 03 |
| `output/slides/*.pdf` | Per-section slides | Template Stage 03 |
| `output/web/` | Combined Markdown, HTML index and section pages | Template Stage 03 |
| `output/reports/validation_report.json` | Validation results | Template Stage 04 |
| `output/reports/artifact_manifest.json` | Stable output inventory | Template artifact collector |
| `output/reports/rendered_provenance.json` | Render and validation evidence binding | Template rendered-provenance writer |
| `output/data/publication_ledger.json` | History of issued releases | Template release workflow |
| `output/logs/*.log` | Pipeline logs, when enabled | Template pipeline runner |

In a Template monorepo run, Stage 05 copies deliverables to the monorepo's
`output/templates/template_eda_notebook/` shareable output tree.

## Snapshot and release evidence

The [Template artifact collector](https://github.com/docxology/template/blob/5f6566160ed5787b91a20fab984d31ce1366a8ee/infrastructure/core/pipeline/artifacts/_manifest.py)
records project-relative paths, byte sizes and SHA-256 digests. In the
standalone fallback scan, `standalone-output-scan` with stage number `0`
identifies inventory admission. `contract_match: true` on these rows describes
that admission. The timestamp is blank when `SOURCE_DATE_EPOCH` is unset or has
non-digit content. The [stable inventory rules](https://github.com/docxology/template/blob/5f6566160ed5787b91a20fab984d31ce1366a8ee/infrastructure/core/pipeline/artifacts/_inventory.py)
exclude the manifest itself, validation and provenance reports, and logs.
Use the separate validation report and source-bound provenance from a fresh
render when you need evidence for a specific revision. The tracked historical
manifest at `7d7bcc1` has no `inventory_mode`, a field required by the current
pinned parser. Its file digests describe that checked-in output snapshot.

The [August 2026 standalone mirror](https://github.com/docxology/template_eda_notebook/tree/7b1d99739c530b6293d4dcbf447115b0d8f62979)
preserves the same manifest and all 32 recorded artifacts. The nine chapters
under its `manuscript/` directory match the source hashes in the retained
provenance. The same records bind the combined Markdown in that mirror.
Use this revision to inspect the historical output with its matching source.

The [v1.0.0 GitHub release](https://github.com/docxology/template_eda_notebook/releases/tag/v1.0.0)
and [v1.0.0 Zenodo deposit](https://zenodo.org/records/21086293) carry the
same release PDF as `output/data/publication_ledger.json` records. The
[standalone v1.0.0 tag](https://github.com/docxology/template_eda_notebook/tree/476084c10a8a82c864df202903f534f558755b96)
contains a byte-identical copy in `output/pdf/`.
The [concept DOI](https://doi.org/10.5281/zenodo.21086292) covers all versions.
Use the v1.0.0 deposit for the archived bytes and the tracked manifest's
different PDF digest for its working-output snapshot. GitHub reports the
release on June 30, 2026. The ledger timestamp records the release workflow's
receipt write, and [`CITATION.cff`](../CITATION.cff) declares July 10, 2026 as
its release date. Read the GitHub timestamp as the observed publication date.
The [contemporaneous Template release commit](https://github.com/docxology/template/commit/ff46880fc5036420ec92ee85d76915db588a9b75)
records running `scripts/publish_project_release.py --reserve-doi-first --production`.
Its [publisher option handling](https://github.com/docxology/template/blob/ff46880fc5036420ec92ee85d76915db588a9b75/scripts/publish_project_release.py#L89-L125)
defines dry run as opt-in and selects production when requested. This agrees
with `dry_run: false` and `sandbox: false` in the ledger. The exact upstream
checkout and working-tree state at invocation remain unverified. The
[pairing checker](https://github.com/docxology/template/blob/5f6566160ed5787b91a20fab984d31ce1366a8ee/infrastructure/publishing/release/release_pairing.py)
checks recorded fields. Verify archived bytes against the release asset.

## Adding a New Output File

1. Add the figure-data preparer in `src/template_eda_notebook/eda/figures.py` (returns a dataclass of
   numbers; no matplotlib) with a test in `tests/test_figures.py`.
2. Plot it in `scripts/eda_analysis.py` and write the PNG under
   `output/figures/`.
3. Append a row to the table above naming the file, role, generator, and stage.
4. If the manuscript references it, add a `{#fig:label}` in the appropriate
   [manuscript section](manuscript/README.md).
5. Re-run the analysis and confirm the new file appears.

## Regeneration sequence

Use the [standalone setup](../README.md#standalone-project-commands) and run
`.venv/bin/python scripts/eda_analysis.py` from the standalone root to rebuild
the analysis and figure outputs. Run the notebook separately if you need fresh
execution evidence. For a full manuscript render and validation, follow the
[standalone render procedure](rendering_pipeline.md#standalone-checkout).

## See Also

- [`output_conventions.md`](output_conventions.md) — layout, regeneration policy, troubleshooting.
- [`rendering_pipeline.md`](rendering_pipeline.md) — manuscript → PDF flow.
- [Manuscript authoring rules](manuscript/AGENTS.md) — manuscript directory and figure protocol.

`output/reports/notebook_execution.json` is the portable scientific summary from
`scripts/execute_notebook.py`: relative source/input hashes, executed-cell count,
audited execution of frozen input/source bytes, observed computations, and the explicitly labeled hash of the actual selected
interpreter path string. Full runtime identity, kernel PID, and absolute loaded
module origins remain in ignored `output/.pipeline/notebook_execution.json`.
Exact prior receipts are retained in ignored `output/.pipeline/notebook_execution_history/`.
The summary is regenerated by the canonical analysis stage; it does not grant
release acceptance or establish the interpreter's executable byte identity.
