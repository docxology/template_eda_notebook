"""Smoke test for the thin EDA analysis script (no mocks; real files)."""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_SCRIPT = _PROJECT_ROOT / "scripts" / "eda_analysis.py"


@pytest.fixture
def isolated_root(tmp_path: Path) -> Path:
    """Create an isolated project root carrying the shipped fixture."""
    dataset_dir = tmp_path / "data"
    dataset_dir.mkdir(parents=True)
    shutil.copyfile(_PROJECT_ROOT / "data" / "measurements.csv", dataset_dir / "measurements.csv")
    return tmp_path


def _load_script_module():
    """Import the script as a module so its run_eda() can be called directly."""
    if str(_PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(_PROJECT_ROOT))
    spec = importlib.util.spec_from_file_location("eda_analysis_under_test", _SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _current_specs(module):
    cleaned, _ = module.clean_dataset(module.load_dataset())
    return module.eda_figure_specs_for_data(
        module.histogram_data(cleaned, "height_cm", bins=10),
        module.correlation_heatmap_data(cleaned),
        module.group_count_data(cleaned),
    )


class TestEdaAnalysisBootstrap:
    """Import bootstrap keeps project source ahead of any optional monorepo root."""

    def test_standalone_layout_has_no_ancestor_path(self, tmp_path):
        module = _load_script_module()
        project = tmp_path / "checkout"
        (project / "src").mkdir(parents=True)
        assert module._bootstrap_paths(project) == (project / "src", project)

    def test_monorepo_layout_appends_monorepo_root_last(self, tmp_path):
        module = _load_script_module()
        monorepo = tmp_path / "monorepo"
        (monorepo / "infrastructure").mkdir(parents=True)
        project = monorepo / "projects" / "templates" / "template_eda_notebook"
        (project / "src").mkdir(parents=True)
        assert module._bootstrap_paths(project) == (project / "src", project, monorepo)

    def test_install_import_paths_keeps_project_source_first(self, tmp_path, monkeypatch):
        module = _load_script_module()
        monorepo = tmp_path / "monorepo"
        (monorepo / "infrastructure").mkdir(parents=True)
        project = monorepo / "projects" / "templates" / "template_eda_notebook"
        (project / "src").mkdir(parents=True)
        monkeypatch.setattr(sys, "path", ["/site-packages"])
        module._install_import_paths(project)
        assert sys.path[0] == str(project / "src")
        assert sys.path.index(str(monorepo)) > sys.path.index("/site-packages")


class TestEdaAnalysisScript:
    """run_eda writes the expected artifacts under a temp project root."""

    def test_writes_figures_and_summary(self, isolated_root):
        module = _load_script_module()
        written = module.run_eda(project_root=isolated_root)
        # Three figures + one summary CSV + one figure registry.
        assert len(written) == 5
        for path in written:
            assert path.exists()
            assert path.stat().st_size > 0

    def test_summary_csv_has_header_and_three_rows(self, isolated_root):
        module = _load_script_module()
        module.run_eda(project_root=isolated_root)
        summary = isolated_root / "output" / "data" / "summary_statistics.csv"
        lines = summary.read_text(encoding="utf-8").strip().splitlines()
        assert lines[0] == "column,count,mean,std,minimum,median,maximum"
        # One row per numeric column.
        assert len(lines) == 4

    def test_figures_are_pngs(self, isolated_root):
        module = _load_script_module()
        module.run_eda(project_root=isolated_root)
        figures_dir = isolated_root / "output" / "figures"
        names = sorted(p.name for p in figures_dir.glob("*.png"))
        assert names == [
            "correlation_heatmap.png",
            "group_counts.png",
            "height_histogram.png",
        ]

    def test_registry_binds_all_manuscript_labels_to_generated_files(self, isolated_root):
        module = _load_script_module()
        written = module.run_eda(project_root=isolated_root)
        registry = isolated_root / "output" / "figures" / "figure_registry.json"
        payload = json.loads(registry.read_text(encoding="utf-8"))

        assert registry in written
        assert {record["label"]: record["filename"] for record in payload["figures"]} == {
            "fig:correlation_heatmap": "correlation_heatmap.png",
            "fig:group_counts": "group_counts.png",
            "fig:height_histogram": "height_histogram.png",
        }
        assert all((registry.parent / record["filename"]).is_file() for record in payload["figures"])
        records = {record["label"]: record for record in payload["figures"]}
        references: set[str] = set()
        for path in (_PROJECT_ROOT / "docs" / "manuscript").glob("*.md"):
            if path.name in {"AGENTS.md", "README.md"}:
                continue
            references.update(re.findall(r"\{#(fig:[A-Za-z0-9_:-]+)\}", path.read_text(encoding="utf-8")))
        assert references == set(records)
        assert all(records[label]["metadata"]["alt_text"].strip() for label in references)
        expected_alt = {spec.label: spec.alt_text for spec in _current_specs(module)}
        assert {label: records[label]["metadata"]["alt_text"] for label in references} == expected_alt

    def test_incomplete_figure_set_cannot_write_registry(self, isolated_root):
        module = _load_script_module()
        module.run_eda(project_root=isolated_root)
        figures = isolated_root / "output" / "figures"
        bad_registry = isolated_root / "negative" / "figure_registry.json"

        with pytest.raises(ValueError, match="missing generated figure file"):
            module.write_generated_figure_registry(
                bad_registry,
                _current_specs(module),
                [figures / "height_histogram.png", figures / "group_counts.png"],
                schema_version=module.FIGURE_REGISTRY_SCHEMA,
            )

        assert not bad_registry.exists()

    def test_deleted_figure_cannot_regenerate_registry(self, isolated_root):
        module = _load_script_module()
        module.run_eda(project_root=isolated_root)
        figures = isolated_root / "output" / "figures"
        heatmap = figures / "correlation_heatmap.png"
        heatmap.unlink()

        with pytest.raises(ValueError, match="generated figure path.*do not exist"):
            module.write_generated_figure_registry(
                isolated_root / "negative" / "figure_registry.json",
                _current_specs(module),
                [
                    figures / "height_histogram.png",
                    figures / "group_counts.png",
                    heatmap,
                ],
                schema_version=module.FIGURE_REGISTRY_SCHEMA,
            )

    def test_project_root_analyzes_its_own_dataset(self, tmp_path):
        dataset_dir = tmp_path / "data"
        dataset_dir.mkdir(parents=True)
        (dataset_dir / "measurements.csv").write_text(
            "subject_id,group,height_cm,weight_kg,resting_hr_bpm\n"
            "A,alpha,150,50,60\n"
            "B,alpha,160,55,65\n"
            "C,beta,170,60,70\n"
            "D,beta,,65,75\n",
            encoding="utf-8",
        )
        module = _load_script_module()
        module.run_eda(project_root=tmp_path)

        summary = tmp_path / "output" / "data" / "summary_statistics.csv"
        rows = {
            parts[0]: parts
            for parts in (line.split(",") for line in summary.read_text(encoding="utf-8").strip().splitlines()[1:])
        }
        # One incomplete row is dropped, leaving three complete observations.
        assert rows["height_cm"][1] == "3"
        assert float(rows["height_cm"][2]) == pytest.approx(160.0)

    def test_missing_isolated_dataset_raises(self, tmp_path):
        module = _load_script_module()
        with pytest.raises(FileNotFoundError, match="dataset CSV not found"):
            module.run_eda(project_root=tmp_path)

    def test_default_dataset_path_stays_on_repository_fixture(self):
        module = _load_script_module()
        assert module._dataset_path(None) is None
        assert len(module.load_dataset(module._dataset_path(None))) == 120
        assert module._dataset_path(Path("/isolated")) == Path("/isolated/data/measurements.csv")
