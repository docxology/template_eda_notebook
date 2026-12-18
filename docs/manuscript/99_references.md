# References {#sec:references}

Pandoc reads the local `references.bib` next to the manuscript during PDF
rendering. The [archived standalone bibliography](https://github.com/docxology/template_eda_notebook/blob/7d7bcc1418b66f58d803f63882afc0dcf2e6821b/docs/manuscript/references.bib) is a public reference copy.
The build invokes Pandoc with `--natbib` and resolves each manuscript citation
against the local bibliography.

To validate that `references.bib` is syntactically clean and contains the required fields per entry type:

```bash
uv run python -m infrastructure.reference.citation.cli validate \
    projects/templates/template_eda_notebook/manuscript/references.bib --strict
```
