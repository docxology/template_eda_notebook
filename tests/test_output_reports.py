"""Integrity checks for the committed output provenance reports."""

from __future__ import annotations

import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest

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


class _BibliographyLinks(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.local: list[str] = []
        self.text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if name != "href" or not value:
                continue
            url = urlsplit(value)
            if not url.scheme and not url.netloc and Path(unquote(url.path)).name == "references.bib":
                self.local.append(value)

    def handle_data(self, data: str) -> None:
        self.text.append(data)


@pytest.mark.parametrize("filename", ["index.html", "manuscript__99_references.html"])
def test_shipped_bibliography_has_no_dangling_link(filename: str) -> None:
    page = _PROJECT_ROOT / "output/web" / filename
    parser = _BibliographyLinks()
    parser.feed(page.read_text(encoding="utf-8"))
    parser.close()
    assert "docs/manuscript/references.bib" in "".join(parser.text)
    assert not parser.local, f"{filename} still links to {parser.local}"
    entries = _load("artifact_manifest.json")["entries"]
    assert sum(entry["path"] == f"output/web/{filename}" for entry in entries) == 1


def test_bibliography_source_and_combined_manuscript_match_render_evidence() -> None:
    source = "docs/manuscript/99_references.md"
    combined = "output/web/_combined_manuscript.md"
    section = _PROJECT_ROOT / source
    rendered = _PROJECT_ROOT / combined
    text = rendered.read_text(encoding="utf-8")
    assert "docs/manuscript/references.bib" in text
    assert "](references.bib)" not in text

    composition = _load("manuscript_composition.json")
    (entry,) = [item for item in composition["ordered_inputs"] if item["path"] == source]
    assert (entry["sha256"], entry["size_bytes"]) == (_sha256(section), section.stat().st_size)
    assert composition["combined_path"] == combined
    assert composition["combined_sha256"] == _sha256(rendered)
    assert composition["combined_size_bytes"] == rendered.stat().st_size

    provenance = _load("rendered_provenance.json")
    (record,) = [item for item in provenance["consumed_manuscript"] if item["source_path"] == source]
    assert record["source_sha256"] == _sha256(section)
    assert record["rendered_path"] == combined
    assert record["rendered_sha256"] == _sha256(rendered)
    evidence = provenance["evidence_files"]
    for key, path in {
        "artifact_manifest": "output/reports/artifact_manifest.json",
        "composition_manifest": "output/reports/manuscript_composition.json",
        "combined_manuscript": combined,
        "validation_report": "output/reports/validation_report.json",
    }.items():
        assert evidence[key]["path"] == path
        assert evidence[key]["sha256"] == _sha256(_PROJECT_ROOT / path)
