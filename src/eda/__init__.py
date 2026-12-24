"""Legacy ``eda`` import surface backed by the canonical package.

Compatibility shim: this subpackage re-exports
:mod:`template_eda_notebook.eda` so existing ``import eda`` callers keep
working. All behaviour lives in the canonical package; new code should import
``template_eda_notebook.eda``.
"""

from __future__ import annotations

from template_eda_notebook.eda import (
    CORRELATION_COLOR_LIMITS,
    EDA_FIGURE_SPECS,
    FIGURE_REGISTRY_SCHEMA,
    CleaningReport,
    ColumnSummary,
    CorrelationFigureData,
    DatasetSchema,
    EdaFigureSpec,
    GroupCountFigureData,
    HistogramFigureData,
    build_binding_receipt,
    clean_dataset,
    correlation_heatmap_data,
    correlation_matrix,
    default_dataset_path,
    eda_figure_spec,
    eda_figure_specs_for_data,
    group_count_data,
    group_means,
    histogram_data,
    load_dataset,
    normalize_numeric,
    numeric_columns,
    strongest_pairs,
    summary_statistics,
    validate_binding,
)

__all__ = [
    "CORRELATION_COLOR_LIMITS",
    "EDA_FIGURE_SPECS",
    "FIGURE_REGISTRY_SCHEMA",
    "CleaningReport",
    "ColumnSummary",
    "CorrelationFigureData",
    "DatasetSchema",
    "EdaFigureSpec",
    "GroupCountFigureData",
    "HistogramFigureData",
    "build_binding_receipt",
    "clean_dataset",
    "correlation_heatmap_data",
    "correlation_matrix",
    "default_dataset_path",
    "eda_figure_spec",
    "eda_figure_specs_for_data",
    "group_count_data",
    "group_means",
    "histogram_data",
    "load_dataset",
    "normalize_numeric",
    "numeric_columns",
    "strongest_pairs",
    "summary_statistics",
    "validate_binding",
]
