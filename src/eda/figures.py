"""Compatibility shim for :mod:`template_eda_notebook.eda.figures`."""

from __future__ import annotations

from template_eda_notebook.eda.figures import (
    CORRELATION_COLOR_LIMITS,
    EDA_FIGURE_SPECS,
    FIGURE_REGISTRY_SCHEMA,
    CorrelationFigureData,
    EdaFigureSpec,
    GroupCountFigureData,
    HistogramFigureData,
    correlation_heatmap_data,
    eda_figure_spec,
    eda_figure_specs_for_data,
    group_count_data,
    histogram_data,
)

__all__ = [
    "CORRELATION_COLOR_LIMITS",
    "EDA_FIGURE_SPECS",
    "FIGURE_REGISTRY_SCHEMA",
    "CorrelationFigureData",
    "EdaFigureSpec",
    "GroupCountFigureData",
    "HistogramFigureData",
    "correlation_heatmap_data",
    "eda_figure_spec",
    "eda_figure_specs_for_data",
    "group_count_data",
    "histogram_data",
]
