# Local EDA interfaces

Import the functions below from the installed
[`template_eda_notebook.eda`](../../src/template_eda_notebook/eda/README.md)
package. Use the [standalone setup](../../README.md#standalone-project-commands)
to install the matching Template SDK and project dependencies.

| Interface | Inputs and outputs |
| --- | --- |
| [Dataset loading](../../src/template_eda_notebook/eda/dataset.py) | `load_dataset(path=None)` loads the shipped fixture by default or a supplied CSV. Configured numeric columns are coerced to numbers when present. Unparseable numeric values become missing cells, and an absent file raises `FileNotFoundError`. `DatasetSchema` describes the identifier, group and numeric columns. |
| [Cleaning and scaling](../../src/template_eda_notebook/eda/cleaning.py) | `clean_dataset(frame, schema=None)` returns a complete-case frame and input, output and dropped row counts. `normalize_numeric(frame, schema=None)` returns a copy with numeric features standardized using sample standard deviation; constant columns become zero. |
| [Descriptive statistics](../../src/template_eda_notebook/eda/statistics.py) | `summary_statistics` computes one summary per present numeric feature. `group_means` returns numeric means by group. |
| [Correlation](../../src/template_eda_notebook/eda/correlation.py) | `correlation_matrix` returns Pearson coefficients in schema order. `strongest_pairs(matrix, top_n=3)` ranks distinct unordered pairs by absolute correlation and returns their signed values. A negative limit raises `ValueError`. |
| [Figure data](../../src/template_eda_notebook/eda/figures.py) | `histogram_data`, `group_count_data`, and `correlation_heatmap_data` return plot-ready values. `eda_figure_specs_for_data` derives alternate text from those values. |

## Local commands

Run [`scripts/eda_analysis.py`](../../scripts/eda_analysis.py) from the
prepared checkout. It generates a summary CSV and three PNGs and registers
per-figure captions, alternate text and producer names for the manuscript.
[The notebook runner](../../scripts/execute_notebook.py) runs the checked-in
walkthrough with the selected interpreter and verifies its fresh outputs.

See the [rendering guide](../rendering_pipeline.md) for the Template stages
that consume the figure files and registry.

## Notebook binding

[`data/notebook_binding.json`](../../data/notebook_binding.json) uses
`template-eda-notebook-binding-v1`. The [binding helpers](../../src/template_eda_notebook/eda/notebook_binding.py)
compute two SHA-256 digests. The notebook digest hashes a compact JSON array
of concatenated code-cell source strings in notebook order. Markdown cells,
cell metadata, saved outputs, and execution counts are outside that digest.
The source digest hashes compact, key-sorted JSON containing each declared
relative path and the SHA-256 of its raw file bytes, ordered by path.

The scope is the notebook and the source list declared by
[`scripts/refresh_notebook_binding.py`](../../scripts/refresh_notebook_binding.py).
The separate analysis script `scripts/eda_analysis.py` and its path helper
`src/template_eda_notebook/project_paths.py` are outside that list. Use the
[artifact inventory](../output_inventory.md) for analysis and render evidence.
Fresh notebook execution produces a separate evidence report.

From the prepared standalone checkout, verify the checked-in binding with
`.venv/bin/python -I -m pytest tests/test_notebook_binding.py`. The validator
returns issue messages for malformed or unresolved inputs and digest drift.
After an intentional change to a bound input, run
`.venv/bin/python scripts/refresh_notebook_binding.py` to rewrite the checked-in
receipt, then rerun the test.
