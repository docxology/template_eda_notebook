"""Guard against broken relative links in root and docs Markdown."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
_FENCE = re.compile(r"```.*?```", re.DOTALL)
_INLINE_CODE = re.compile(r"`([^`\n]+)`")
_MANUSCRIPT_PATH = re.compile(r"[A-Za-z0-9_./*<>:-]*manuscript/[A-Za-z0-9_./*<>-]+")
_MONOREPO_PREFIX = "projects/templates/template_eda_notebook/"


def _markdown_files() -> list[Path]:
    files = [
        _PROJECT_ROOT / "README.md",
        _PROJECT_ROOT / "AGENTS.md",
        _PROJECT_ROOT / "STANDALONE.md",
    ]
    files.extend(sorted((_PROJECT_ROOT / "docs").rglob("*.md")))
    return [path for path in files if path.is_file()]


def _scanned_markdown_files() -> list[Path]:
    """Markdown files whose inline code paths must resolve from the project root."""
    files = [
        *_markdown_files(),
        _PROJECT_ROOT / "TODO.md",
        _PROJECT_ROOT / "src" / "AGENTS.md",
        _PROJECT_ROOT / "src" / "template_eda_notebook" / "AGENTS.md",
    ]
    return [path for path in files if path.is_file()]


def _normalize_reference(reference: str) -> str:
    reference = reference.strip().strip("`")
    if reference.startswith(_MONOREPO_PREFIX):
        reference = reference[len(_MONOREPO_PREFIX) :]
    if reference.startswith("./"):
        reference = reference[2:]
    return reference


def _reference_resolves(reference: str) -> bool:
    target = _PROJECT_ROOT / _normalize_reference(reference)
    if any(character in reference for character in "*?["):
        return any(target.parent.glob(target.name))
    return target.exists()


def _inline_manuscript_references(path: Path) -> list[str]:
    references: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        for code in _INLINE_CODE.findall(line):
            references.extend(match.group(0) for match in _MANUSCRIPT_PATH.finditer(code))
    return references


def _claim_ledger_references() -> list[tuple[str, str]]:
    payload = yaml.safe_load((_PROJECT_ROOT / "data" / "claim_ledger.yaml").read_text(encoding="utf-8"))
    entries: list[tuple[str, str]] = []
    for claim in payload["claims"]:
        claim_id = claim["claim_id"]
        for field in ("artifact_path", "source"):
            value = str(claim.get(field, "")).strip()
            entries.append((f"{claim_id}.{field}", value.split()[0] if value else ""))
    return entries


def _relative_links(path: Path) -> list[str]:
    text = _FENCE.sub("", path.read_text(encoding="utf-8"))
    links: list[str] = []
    for match in _LINK.finditer(text):
        target = match.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = target.split("#", 1)[0].split("?", 1)[0]
        if target:
            links.append(target)
    return links


@pytest.mark.parametrize("path", _markdown_files(), ids=lambda p: str(p.relative_to(_PROJECT_ROOT)))
def test_relative_markdown_links_resolve(path: Path) -> None:
    missing = [target for target in _relative_links(path) if not (path.parent / target).resolve().exists()]
    assert missing == [], f"{path.relative_to(_PROJECT_ROOT)} has broken relative links: {missing}"


@pytest.mark.parametrize(
    "path",
    _scanned_markdown_files(),
    ids=lambda path: str(path.relative_to(_PROJECT_ROOT)),
)
def test_inline_manuscript_paths_resolve(path: Path) -> None:
    missing = [reference for reference in _inline_manuscript_references(path) if not _reference_resolves(reference)]
    assert missing == [], f"{path.relative_to(_PROJECT_ROOT)} has unresolved manuscript paths: {missing}"


@pytest.mark.parametrize(
    ("label", "reference"),
    _claim_ledger_references(),
    ids=lambda value: value if isinstance(value, str) else "-",
)
def test_claim_ledger_paths_resolve(label: str, reference: str) -> None:
    assert reference, f"claim ledger entry {label} does not declare a path"
    assert _reference_resolves(reference), f"claim ledger entry {label} points at missing path {reference}"
