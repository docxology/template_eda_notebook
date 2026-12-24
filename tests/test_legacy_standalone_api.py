"""Exercise the legacy ``eda`` import surface backed by the canonical package."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

import eda
import eda.correlation as legacy_correlation
import project_paths
import template_eda_notebook.eda as canonical
import template_eda_notebook.eda.correlation as canonical_correlation
from eda.generate import generate_measurements
from eda.notebook_binding import build_binding_receipt, validate_binding


def test_legacy_modules_reexport_canonical_implementation() -> None:
    assert eda.load_dataset is canonical.load_dataset
    assert eda.strongest_pairs is canonical.strongest_pairs
    assert legacy_correlation.strongest_pairs is canonical_correlation.strongest_pairs


def test_legacy_loader_accepts_custom_schema(tmp_path: Path) -> None:
    schema = eda.DatasetSchema(id_column="id", group_column="cohort", numeric_columns=("x", "y"))
    fixture = tmp_path / "values.csv"
    fixture.write_text("id,cohort,x,y\nq,a,1,3\nw,b,2,3\ne,a,bad,3\n", encoding="utf-8")

    assert schema.all_columns == ("id", "cohort", "x", "y")
    assert eda.default_dataset_path().is_file()
    assert len(eda.load_dataset()) > 0
    frame = eda.load_dataset(fixture, schema=schema)
    with pytest.raises(FileNotFoundError):
        eda.load_dataset(tmp_path / "missing.csv")

    cleaned, report = eda.clean_dataset(frame, schema)
    assert (report.rows_in, report.rows_out, report.dropped) == (3, 2, 1)
    assert eda.numeric_columns(cleaned, schema) == ["x", "y"]
    normalized = eda.normalize_numeric(cleaned, schema)
    assert normalized["x"].mean() == pytest.approx(0)
    assert normalized["x"].std() == pytest.approx(1)
    assert normalized["y"].tolist() == [0.0, 0.0]
    assert cleaned["y"].tolist() == [3, 3]


def test_legacy_statistics_and_figure_data_use_cleaned_rows() -> None:
    cleaned, _ = eda.clean_dataset(eda.load_dataset())
    summaries = eda.summary_statistics(cleaned)
    assert [summary.column for summary in summaries] == eda.numeric_columns(cleaned)
    assert all(summary.count == len(cleaned) for summary in summaries)
    assert set(eda.group_means(cleaned).index) == set(cleaned["group"])
    with pytest.raises(KeyError):
        eda.group_means(cleaned.drop(columns="group"))

    matrix = eda.correlation_matrix(cleaned)
    pairs = eda.strongest_pairs(matrix, top_n=2)
    assert len(pairs) == 2 and abs(pairs[0][2]) >= abs(pairs[1][2])
    assert eda.strongest_pairs(pd.DataFrame([[1.0, float("nan")], [float("nan"), 1.0]])) == []
    with pytest.raises(ValueError):
        eda.strongest_pairs(matrix, top_n=-1)

    expected = eda.histogram_data(cleaned, "height_cm")
    assert len(expected.counts) == 10 and sum(expected.counts) == len(cleaned)
    with pytest.raises(ValueError):
        eda.histogram_data(cleaned, "height_cm", bins=0)
    with pytest.raises(KeyError):
        eda.histogram_data(cleaned, "unknown")
    with pytest.raises(KeyError):
        eda.group_count_data(cleaned.drop(columns="group"))

    groups = eda.group_count_data(cleaned)
    assert groups.labels == sorted(groups.labels) and sum(groups.counts) == len(cleaned)
    heatmap = eda.correlation_heatmap_data(cleaned)
    assert heatmap.labels == list(matrix.columns)
    assert heatmap.values == matrix.to_numpy().tolist()
    assert eda.eda_figure_spec("fig:height_histogram").filename == "height_histogram.png"
    with pytest.raises(KeyError):
        eda.eda_figure_spec("fig:unknown")


def test_legacy_generator_and_output_paths_are_deterministic(tmp_path: Path) -> None:
    left = generate_measurements(n_rows=12, seed=4)
    right = generate_measurements(n_rows=12, seed=4)
    pd.testing.assert_frame_equal(left, right)
    assert len(left) == 12
    assert generate_measurements(n_rows=0).empty

    root = Path(__file__).resolve().parents[1]
    assert project_paths.resolve_project_root("absent_legacy_module") == root
    assert project_paths.project_output_dirs()["output"] == root / "output"
    assert project_paths.project_output_dirs(tmp_path)["reports"] == tmp_path / "output/reports"


def test_legacy_binding_distinguishes_notebook_and_source_changes(tmp_path: Path) -> None:
    notebook = tmp_path / "tiny.ipynb"
    source = tmp_path / "source.py"
    source.write_text("value = 1\n", encoding="utf-8")
    notebook.write_text(json.dumps({"cells": [{"cell_type": "code", "source": ["print(1)"]}]}))
    receipt = build_binding_receipt(tmp_path, notebook.name, [source.name])
    assert validate_binding(receipt, tmp_path) == ()

    source.write_text("value = 2\n", encoding="utf-8")
    assert validate_binding(receipt, tmp_path) == ("source digest drift",)
    notebook.write_text(json.dumps({"cells": [{"cell_type": "code", "source": ["print(2)"]}]}))
    assert validate_binding(receipt, tmp_path) == ("notebook code-cell digest drift", "source digest drift")

    notebook.write_text(json.dumps({"cells": {}}))
    source.unlink()
    issues = validate_binding(receipt, tmp_path)
    assert any(issue.startswith("notebook cannot be parsed:") for issue in issues)
    assert any(issue.startswith("source binding cannot be resolved:") for issue in issues)
    assert validate_binding({}, tmp_path) == ("notebook binding requires notebook and sources",)
