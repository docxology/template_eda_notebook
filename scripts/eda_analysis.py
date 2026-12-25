#!/usr/bin/env python3
"""Run tested EDA preparers and emit figures, summary data, and provenance."""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _bootstrap_paths(project_root: Path) -> tuple[Path, ...]:
    """Return import paths in priority order for the current checkout layout.

    Project source always wins. The monorepo root is only added when the
    checkout really has the ``projects/templates/<name>`` layout and ships the
    ``infrastructure`` package; it is appended last so it can never shadow
    project source or the installed SDK.
    """
    paths: list[Path] = [project_root / "src", project_root]
    if len(project_root.parents) >= 3:
        monorepo_root = project_root.parents[2]
        if project_root.parent.name == "templates" and (monorepo_root / "infrastructure").is_dir():
            paths.append(monorepo_root)
    return tuple(paths)


def _install_import_paths(project_root: Path) -> None:
    paths = _bootstrap_paths(project_root)
    for path in reversed(paths[:2]):
        text = str(path)
        if text not in sys.path:
            sys.path.insert(0, text)
    for path in paths[2:]:
        text = str(path)
        if text not in sys.path:
            sys.path.append(text)


_install_import_paths(PROJECT_ROOT)

import matplotlib.pyplot as plt  # noqa: E402

from infrastructure.documentation.generated_figure_registry import (  # noqa: E402
    write_generated_figure_registry,
)
from template_eda_notebook.eda import (  # noqa: E402
    CORRELATION_COLOR_LIMITS,
    FIGURE_REGISTRY_SCHEMA,
    clean_dataset,
    correlation_heatmap_data,
    eda_figure_spec,
    eda_figure_specs_for_data,
    group_count_data,
    histogram_data,
    load_dataset,
    summary_statistics,
)
from template_eda_notebook.project_paths import project_output_dirs  # noqa: E402


def _dataset_path(project_root: Path | None) -> Path | None:
    """Resolve the dataset for an isolated project root, or the default fixture."""
    if project_root is None:
        return None
    return Path(project_root) / "data" / "measurements.csv"


def run_eda(project_root: Path | None = None) -> list[Path]:
    """Execute the EDA pipeline, optionally against an isolated project root."""
    dirs = project_output_dirs(project_root)
    figures_dir = dirs["figures"]
    data_dir = dirs["data"]
    figures_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)

    cleaned, _report = clean_dataset(load_dataset(_dataset_path(project_root)))
    written: list[Path] = []

    hist = histogram_data(cleaned, "height_cm", bins=10)
    fig, ax = plt.subplots()
    ax.bar(hist.edges[:-1], hist.counts, width=[b - a for a, b in zip(hist.edges, hist.edges[1:])], align="edge")
    ax.set_title("Height distribution")
    ax.set_xlabel("height_cm")
    ax.set_ylabel("count")
    hist_path = figures_dir / eda_figure_spec("fig:height_histogram").filename
    fig.savefig(hist_path, dpi=120)
    plt.close(fig)
    written.append(hist_path)

    heat = correlation_heatmap_data(cleaned)
    fig, ax = plt.subplots()
    ax.imshow(
        heat.values,
        vmin=CORRELATION_COLOR_LIMITS[0],
        vmax=CORRELATION_COLOR_LIMITS[1],
        cmap="coolwarm",
    )
    ax.set_xticks(range(len(heat.labels)), heat.labels, rotation=45, ha="right")
    ax.set_yticks(range(len(heat.labels)), heat.labels)
    ax.set_title("Feature correlation")
    heat_path = figures_dir / eda_figure_spec("fig:correlation_heatmap").filename
    fig.savefig(heat_path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    written.append(heat_path)

    groups = group_count_data(cleaned)
    fig, ax = plt.subplots()
    ax.bar(groups.labels, groups.counts)
    ax.set_title("Rows per group")
    group_path = figures_dir / eda_figure_spec("fig:group_counts").filename
    fig.savefig(group_path, dpi=120)
    plt.close(fig)
    written.append(group_path)

    summary_path = data_dir / "summary_statistics.csv"
    lines = ["column,count,mean,std,minimum,median,maximum"]
    for stat in summary_statistics(cleaned):
        lines.append(
            f"{stat.column},{stat.count},{stat.mean:.6f},{stat.std:.6f},"
            f"{stat.minimum:.6f},{stat.median:.6f},{stat.maximum:.6f}"
        )
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    written.append(summary_path)

    registry_path = write_generated_figure_registry(
        figures_dir / "figure_registry.json",
        eda_figure_specs_for_data(hist, heat, groups),
        [hist_path, heat_path, group_path],
        schema_version=FIGURE_REGISTRY_SCHEMA,
    )
    written.append(registry_path)

    return written


def main() -> None:
    """CLI entry point."""
    for path in run_eda():
        print(path)


if __name__ == "__main__":
    main()
