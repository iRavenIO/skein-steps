"""Every link of a page to a file of this repository leads to one, and to a heading it has."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\]\((?!https?:|mailto:)([^)\s#]*)(?:#([^)\s]+))?\)")
# A package page goes to PyPI, so it links with full addresses; these are checked as files too.
OURS = "https://github.com/iRavenIO/skein-steps/blob/main/"
CODE = re.compile(r"^ *```.*?^ *```", re.S | re.M)
# The template names the wiki page that its step gets in a new package.
NOT_YET = {("templates/package/README.md", "wiki/step-echo.md")}


def pages() -> list[Path]:
    """The pages git knows or would add, but not the task files, which are history."""
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "*.md"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split("\0")
    paths = [ROOT / name for name in listed if name and not name.startswith("tasks/")]
    return [path for path in paths if path.is_file()]


def anchors(path: Path) -> set[str]:
    """The names GitHub gives to the headings of a page."""
    text = CODE.sub("", path.read_text(encoding="utf-8"))
    names: set[str] = set()
    for title in re.findall(r"^#+ +(.+?) *$", text, re.M):
        shown = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title).lower()
        name = re.sub(r"[^\w\- ]", "", shown).replace(" ", "-")
        number = 1
        while (unique := name if number == 1 else f"{name}-{number - 1}") in names:
            number += 1
        names.add(unique)
    return names


def broken(page: Path, text: str) -> list[str]:
    """The links in the text of a page that lead nowhere."""
    found = []
    shown = CODE.sub("", text)
    ours = re.findall(rf"\]\({re.escape(OURS)}([^)\s#]+)(?:#([^)\s]+))?\)", shown)
    for target, anchor, base in [(t, a, None) for t, a in LINK.findall(shown)] + [
        (t, a, ROOT) for t, a in ours
    ]:
        name = page.relative_to(ROOT).as_posix()
        path = (base or page.parent) / target if target else page
        if (name, target) in NOT_YET:
            continue
        # A page of the repository links only into the repository: a clone has nothing beside it.
        if not path.resolve().is_relative_to(ROOT) or not path.exists():
            found.append(f"{name}: {target}")
        elif anchor and path.suffix == ".md" and anchor not in anchors(path):
            found.append(f"{name}: {target}#{anchor}")
    return found


def test_every_link_leads_somewhere() -> None:
    faults = [fault for page in pages() for fault in broken(page, page.read_text("utf-8"))]
    assert faults == []


@pytest.mark.parametrize(
    ("link", "faults"),
    [
        ("[a](steps.md)", 0),
        ("[a](steps.md#what-belongs-in-a-package)", 0),
        ("[a](https://example.com/b#c)", 0),
        ("```text\n[a](nothing.md)\n```", 0),
        ("[a](nothing.md)", 1),
        ("[a](steps.md#no-such-heading)", 1),
        ("[a](#no-such-heading)", 1),
        ("[a](../../Core/README.md)", 1),
        (f"[a]({OURS}docs/nothing.md)", 1),
    ],
)
def test_a_broken_link_is_found(link: str, faults: int) -> None:
    assert len(broken(ROOT / "docs" / "layout.md", link)) == faults
