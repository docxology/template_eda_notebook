"""Tests for the dataset loader and schema.

> **Template Exemplar Note**: This module enforces the Zero-Mock policy and
> targets high coverage on `src/` (≥90% gate in `pyproject.toml`; live
> percentage in `docs/_generated/COUNTS.md`). All tests use the shipped CSV
> fixture or real temp files — never a mock.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import template_eda_notebook.eda.dataset as dataset_module
from template_eda_notebook.eda.dataset import (
    DatasetSchema,
    default_dataset_path,
    load_dataset,
    numeric_columns,
)

_PROJECT_ROOT = Path(__file__).resolve().parents[1]


class TestDatasetSchema:
    """Schema is a frozen, predictable description of the dataset."""

    def test_default_columns(self):
        schema = DatasetSchema()
        assert schema.id_column == "subject_id"
        assert schema.group_column == "group"
        assert schema.numeric_columns == ("height_cm", "weight_kg", "resting_hr_bpm")

    def test_all_columns_property(self):
        schema = DatasetSchema()
        assert schema.all_columns == (
            "subject_id",
            "group",
            "height_cm",
            "weight_kg",
            "resting_hr_bpm",
        )


class TestLoadDataset:
    """Loading the shipped fixture yields a typed, NaN-preserving frame."""

    def test_default_fixture_loads(self):
        frame = load_dataset()
        assert isinstance(frame, pd.DataFrame)
        assert list(frame.columns) == [
            "subject_id",
            "group",
            "height_cm",
            "weight_kg",
            "resting_hr_bpm",
        ]
        assert len(frame) == 120

    def test_numeric_columns_are_float(self):
        frame = load_dataset()
        for column in ("height_cm", "weight_kg", "resting_hr_bpm"):
            assert frame[column].dtype == float

    def test_missing_values_preserved_as_nan(self):
        frame = load_dataset()
        # The fixture intentionally ships blank cells; loading must surface them
        # as NaN rather than dropping or imputing.
        assert frame["weight_kg"].isna().sum() >= 1
        assert frame["height_cm"].isna().sum() >= 1

    def test_default_path_points_at_fixture(self):
        path = default_dataset_path()
        assert path.name == "measurements.csv"
        assert path.exists()

    def test_explicit_path_round_trip(self, tmp_path):
        csv = tmp_path / "tiny.csv"
        csv.write_text(
            "subject_id,group,height_cm,weight_kg,resting_hr_bpm\nA,alpha,180,80,60\nB,beta,160,55,70\n",
            encoding="utf-8",
        )
        frame = load_dataset(csv)
        assert len(frame) == 2
        assert frame["height_cm"].tolist() == [180.0, 160.0]

    def test_garbage_numeric_coerced_to_nan(self, tmp_path):
        csv = tmp_path / "messy.csv"
        csv.write_text(
            "subject_id,group,height_cm,weight_kg,resting_hr_bpm\nA,alpha,notanumber,80,60\n",
            encoding="utf-8",
        )
        frame = load_dataset(csv)
        assert np.isnan(frame["height_cm"].iloc[0])

    def test_missing_file_raises(self, tmp_path):
        with pytest.raises(FileNotFoundError, match="dataset CSV not found"):
            load_dataset(tmp_path / "nope.csv")

    def test_absent_numeric_column_is_skipped(self, tmp_path):
        # A CSV that omits one of the schema's numeric columns must load
        # cleanly: the coercion loop skips the absent column rather than
        # raising. Exercises the ``column in frame.columns`` False branch.
        csv = tmp_path / "partial.csv"
        csv.write_text(
            "subject_id,group,height_cm\nA,alpha,180\nB,beta,160\n",
            encoding="utf-8",
        )
        frame = load_dataset(csv)
        assert list(frame.columns) == ["subject_id", "group", "height_cm"]
        assert "weight_kg" not in frame.columns
        assert pd.api.types.is_numeric_dtype(frame["height_cm"])


class TestNumericColumns:
    """numeric_columns reflects only schema columns actually present."""

    def test_all_present(self):
        frame = load_dataset()
        assert numeric_columns(frame) == ["height_cm", "weight_kg", "resting_hr_bpm"]

    def test_subset_present(self):
        frame = pd.DataFrame({"height_cm": [1.0, 2.0], "group": ["a", "b"]})
        assert numeric_columns(frame) == ["height_cm"]

    def test_custom_schema(self):
        frame = pd.DataFrame({"x": [1.0], "y": [2.0]})
        schema = DatasetSchema(numeric_columns=("x", "y"))
        assert numeric_columns(frame, schema) == ["x", "y"]


class TestInstalledDistribution:
    """An installed wheel resolves the bundled fixture outside the checkout."""

    def test_installed_layout_loads_bundled_dataset(self, tmp_path: Path) -> None:
        prefix = tmp_path / "venv"
        site_packages = prefix / "lib" / "python3.14" / "site-packages"
        shutil.copytree(
            _PROJECT_ROOT / "src" / "template_eda_notebook",
            site_packages / "template_eda_notebook",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        bundled = prefix / "share" / "template_eda_notebook" / "data" / "measurements.csv"
        bundled.parent.mkdir(parents=True)
        shutil.copyfile(_PROJECT_ROOT / "data" / "measurements.csv", bundled)

        dist_info = site_packages / "template_eda_notebook-2.0.0.dist-info"
        dist_info.mkdir()
        (dist_info / "METADATA").write_text(
            "Metadata-Version: 2.1\nName: template-eda-notebook\nVersion: 2.0.0\n",
            encoding="utf-8",
        )
        (dist_info / "RECORD").write_text(
            "template_eda_notebook/__init__.py,,\n"
            "../../../share/template_eda_notebook/data/measurements.csv,,\n",
            encoding="utf-8",
        )

        script = (
            "import sys\n"
            f"sys.path.insert(0, {str(site_packages)!r})\n"
            "import template_eda_notebook as package\n"
            "print(package.default_dataset_path())\n"
            "print(len(package.load_dataset()))\n"
        )
        result = subprocess.run(
            [sys.executable, "-I", "-c", script],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=True,
        )

        assert result.stdout.splitlines() == [str(bundled.resolve()), "120"]


class TestDefaultDatasetResolution:
    """Fallbacks when the source-checkout fixture is unavailable."""

    def test_share_directory_fallback(self, tmp_path: Path, monkeypatch) -> None:
        bundled = tmp_path / "share" / "template_eda_notebook" / "data" / "measurements.csv"
        bundled.parent.mkdir(parents=True)
        shutil.copyfile(_PROJECT_ROOT / "data" / "measurements.csv", bundled)
        monkeypatch.setattr(dataset_module, "_SOURCE_DATASET", tmp_path / "missing.csv")
        monkeypatch.setattr(sys, "prefix", str(tmp_path))
        monkeypatch.setattr(sys, "path", [str(tmp_path / "no-site-packages")])

        assert dataset_module.default_dataset_path() == bundled.resolve()
        assert len(dataset_module.load_dataset()) == 120

    def test_installed_distribution_record_is_preferred(self, tmp_path: Path, monkeypatch) -> None:
        prefix = tmp_path / "venv"
        site_packages = prefix / "lib" / "python3.14" / "site-packages"
        bundled = prefix / "share" / "template_eda_notebook" / "data" / "measurements.csv"
        bundled.parent.mkdir(parents=True)
        shutil.copyfile(_PROJECT_ROOT / "data" / "measurements.csv", bundled)
        dist_info = site_packages / "template_eda_notebook-2.0.0.dist-info"
        dist_info.mkdir(parents=True)
        (dist_info / "METADATA").write_text(
            "Metadata-Version: 2.1\nName: template-eda-notebook\nVersion: 2.0.0\n",
            encoding="utf-8",
        )
        (dist_info / "RECORD").write_text(
            "template_eda_notebook/__init__.py,,\n"
            "../../../share/template_eda_notebook/data/measurements.csv,,\n",
            encoding="utf-8",
        )
        monkeypatch.setattr(dataset_module, "_SOURCE_DATASET", tmp_path / "missing.csv")
        monkeypatch.setattr(sys, "path", [str(site_packages), *sys.path])

        assert dataset_module.default_dataset_path() == bundled.resolve()

    def test_missing_source_and_installed_dataset_returns_missing_path(self, tmp_path: Path, monkeypatch) -> None:
        missing = tmp_path / "missing.csv"
        monkeypatch.setattr(dataset_module, "_SOURCE_DATASET", missing)
        monkeypatch.setattr(sys, "prefix", str(tmp_path / "empty-prefix"))
        monkeypatch.setattr(sys, "path", [str(tmp_path / "no-site-packages")])

        assert dataset_module.default_dataset_path() == missing
        with pytest.raises(FileNotFoundError, match="Pass an explicit path"):
            dataset_module.load_dataset()
