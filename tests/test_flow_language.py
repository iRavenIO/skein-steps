"""The flows of the examples and the documents are written in the language of Skein 0.7."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent.parent
OLD_FORM = re.compile(r"@needs:|WITH [a-z_]+ = ")
NO_FREE_TEXT = re.compile(r"^\s*(RUN|GO|ON|WITH) \[")
SURE_AS_VALUE = re.compile(r"\[sure = (true|false)\]")


def texts() -> list[Path]:
    """The files git knows, but not the task files and the decisions, which are history."""
    listed = subprocess.run(
        [
            "git",
            "ls-files",
            "--cached",
            "--others",
            "--exclude-standard",
            "*.skein",
            "*.md",
            "*.py",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    history = ("tasks/", "docs/DECISIONS.md", "tests/test_flow_language.py")
    return [ROOT / name for name in listed if not name.startswith(history)]


def lines_with(pattern: re.Pattern[str], *suffixes: str) -> list[str]:
    return [
        f"{path.relative_to(ROOT)}:{number}: {line.strip()}"
        for path in texts()
        if path.suffix in suffixes and path.is_file()
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if pattern.search(line)
    ]


def test_there_are_flows_to_check() -> None:
    assert {".skein", ".md", ".py"} <= {path.suffix for path in texts()}


def test_no_file_uses_a_form_that_the_core_removed() -> None:
    assert lines_with(OLD_FORM, ".skein", ".md", ".py") == []


def test_run_go_on_and_with_say_what_they_do() -> None:
    assert lines_with(NO_FREE_TEXT, ".skein", ".md") == []


def test_a_threshold_is_routed_by_the_name_of_its_output() -> None:
    assert lines_with(SURE_AS_VALUE, ".skein", ".md", ".py") == []
