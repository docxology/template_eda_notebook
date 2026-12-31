"""Guard against broken relative links in root and docs Markdown."""

from __future__ import annotations

import re
import tomllib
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
    files.extend(sorted((_PROJECT_ROOT / ".agents/skills").glob("*/SKILL.md")))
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
    reference = reference.removeprefix(_MONOREPO_PREFIX)
    reference = reference.removeprefix("./")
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
    missing = []
    for target in _relative_links(path):
        destination = (path.parent / target).resolve()
        if not destination.is_relative_to(_PROJECT_ROOT) or not destination.exists():
            missing.append(target)
    assert missing == [], f"{path.relative_to(_PROJECT_ROOT)} has broken relative links: {missing}"


def test_references_section_does_not_link_to_a_missing_web_asset() -> None:
    section = _PROJECT_ROOT / "docs/manuscript/99_references.md"
    assert "docs/manuscript/references.bib" in _inline_manuscript_references(section)
    assert all(Path(link).name != "references.bib" for link in _relative_links(section))


def test_standalone_setup_matches_the_lock_and_ci() -> None:
    project = tomllib.loads((_PROJECT_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    lock = tomllib.loads((_PROJECT_ROOT / "uv.lock").read_text(encoding="utf-8"))
    sdk = "research-project-template"
    source = project["tool"]["uv"]["sources"][sdk]
    locked = next(package for package in lock["package"] if package["name"] == sdk)
    git_source, separator, commit = locked["source"]["git"].partition("#")
    assert git_source == f"{source['git']}?tag={source['tag']}"
    assert separator and re.fullmatch(r"[a-f0-9]{40}", commit)
    assert source["tag"] == f"v{locked['version']}"

    command = "uv sync --locked --extra dev --python 3.14"
    for relative in ("README.md", "STANDALONE.md", "docs/verification.md", ".github/workflows/ci.yml"):
        text = (_PROJECT_ROOT / relative).read_text(encoding="utf-8")
        assert command in text, relative
    readme = (_PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    assert readme.index(command) < readme.index("TEMPLATE_SDK_WHEEL")
    assert 'uv pip install --no-sources --python .venv/bin/python "$TEMPLATE_SDK_WHEEL"' in readme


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
