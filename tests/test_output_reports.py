"""Integrity checks for the committed output provenance reports."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_REPORTS = _PROJECT_ROOT / "output" / "reports"


def _load(name: str) -> dict:
    return json.loads((_REPORTS / name).read_text(encoding="utf-8"))


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def test_artifact_manifest_hashes_match_files() -> None:
    manifest = _load("artifact_manifest.json")
    problems: list[str] = []
    for entry in manifest["entries"]:
        path = _PROJECT_ROOT / entry["path"]
        if not path.is_file():
            problems.append(f"{entry['path']}: missing")
        elif _sha256(path) != entry["sha256"] or path.stat().st_size != entry["size_bytes"]:
            problems.append(f"{entry['path']}: digest or size mismatch")
    assert problems == []


def test_manuscript_composition_inputs_exist() -> None:
    composition = _load("manuscript_composition.json")
    missing = [
        item["path"]
        for item in composition["ordered_inputs"]
        if not (_PROJECT_ROOT / item["path"]).is_file()
    ]
    assert missing == []


def test_rendered_provenance_paths_exist() -> None:
    provenance = _load("rendered_provenance.json")
    referenced = [
        record[key]
        for record in provenance["consumed_manuscript"]
        for key in ("source_path", "rendered_path")
    ]
    referenced.extend(record["path"] for record in provenance["evidence_files"].values())
    missing = [reference for reference in referenced if not (_PROJECT_ROOT / reference).is_file()]
    assert missing == []


def test_evidence_registry_source_paths_exist() -> None:
    registry = _load("evidence_registry.json")
    missing = sorted(
        {
            fact["source_path"]
            for fact in registry["sample_facts"]
            if not (_PROJECT_ROOT / fact["source_path"]).is_file()
        }
    )
    assert missing == []
