"""Guard against broken relative links in root and docs Markdown."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
_FENCE = re.compile(r"```.*?```", re.DOTALL)


def _markdown_files() -> list[Path]:
    files = [
        _PROJECT_ROOT / "README.md",
        _PROJECT_ROOT / "AGENTS.md",
        _PROJECT_ROOT / "STANDALONE.md",
    ]
    files.extend(sorted((_PROJECT_ROOT / "docs").rglob("*.md")))
    return [path for path in files if path.is_file()]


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
