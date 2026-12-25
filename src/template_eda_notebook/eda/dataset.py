"""Dataset loading and schema description for the EDA exemplar.

Loads the shipped, deterministic CSV fixture (``data/measurements.csv``) into a
``pandas.DataFrame`` and exposes a small typed schema so downstream cleaning and
statistics code can reason about which columns are numeric without re-sniffing
dtypes everywhere.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from importlib import metadata
from pathlib import Path

import pandas as pd

# The fixture ships next to ``src/`` under the project's ``data/`` directory.
# Resolve relative to this file so the path is correct regardless of the caller's
# working directory (never hard-code an absolute path).
_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_SOURCE_DATASET = _PROJECT_ROOT / "data" / "measurements.csv"
_DISTRIBUTION_NAME = "template_eda_notebook"
_INSTALLED_DATA_PARTS = ("share", "template_eda_notebook", "data", "measurements.csv")


def _installed_dataset_path() -> Path | None:
    """Locate the fixture shipped by an installed wheel, if one is present."""
    try:
        distribution = metadata.distribution(_DISTRIBUTION_NAME)
    except metadata.PackageNotFoundError:
        candidates = [Path(sys.prefix).joinpath(*_INSTALLED_DATA_PARTS)]
    else:
        candidates = [
            Path(distribution.locate_file(file))
            for file in distribution.files or ()
            if tuple(file.parts[-4:]) == _INSTALLED_DATA_PARTS
        ]
        candidates.append(Path(distribution.locate_file("")).joinpath(*_INSTALLED_DATA_PARTS))
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    return None


@dataclass(frozen=True)
class DatasetSchema:
    """Typed description of the measurements dataset.

    Attributes:
        id_column: Per-row identifier column (not analysed numerically).
        group_column: Categorical grouping column.
        numeric_columns: Tuple of column names treated as numeric features.
    """

    id_column: str = "subject_id"
    group_column: str = "group"
    numeric_columns: tuple[str, ...] = ("height_cm", "weight_kg", "resting_hr_bpm")

    @property
    def all_columns(self) -> tuple[str, ...]:
        """Process all columns."""
        return (self.id_column, self.group_column, *self.numeric_columns)


def default_dataset_path() -> Path:
    """Return the path to the shipped CSV fixture.

    Within a source checkout this is ``data/measurements.csv`` relative to the
    project root. An installed wheel serves the same fixture from its bundled
    package data (``share/template_eda_notebook/data/measurements.csv``).
    """
    if _SOURCE_DATASET.is_file():
        return _SOURCE_DATASET
    installed = _installed_dataset_path()
    if installed is not None:
        return installed
    return _SOURCE_DATASET


def load_dataset(
    path: str | Path | None = None,
    *,
    schema: DatasetSchema | None = None,
) -> pd.DataFrame:
    """Load a measurements dataset from CSV.

    Args:
        path: Optional CSV path. Defaults to the shipped fixture
            (``data/measurements.csv``).
        schema: Optional column roles; defaults to :class:`DatasetSchema`.

    Returns:
        A DataFrame with the raw columns; numeric columns may contain ``NaN``
        for missing cells (cleaning is a separate, explicit step).

    Raises:
        FileNotFoundError: If the resolved path does not exist. The message
            names the missing path and explains how to pass an explicit path.
    """
    csv_path = Path(path) if path is not None else default_dataset_path()
    if not csv_path.exists():
        raise FileNotFoundError(
            f"dataset CSV not found: {csv_path}. "
            "Pass an explicit path to load_dataset(path=...)."
        )
    frame = pd.read_csv(csv_path)
    schema = schema or DatasetSchema()
    for column in schema.numeric_columns:
        if column in frame.columns:
            # ``errors='coerce'`` turns blank/garbage cells into NaN rather than
            # masking the problem — the cleaning step decides what to do with them.
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
    return frame


def numeric_columns(frame: pd.DataFrame, schema: DatasetSchema | None = None) -> list[str]:
    """Return the schema's numeric columns that are present in ``frame``.

    Args:
        frame: The dataset.
        schema: Optional schema; defaults to :class:`DatasetSchema`.

    Returns:
        Ordered list of numeric column names present in the frame.
    """
    schema = schema or DatasetSchema()
    return [column for column in schema.numeric_columns if column in frame.columns]
