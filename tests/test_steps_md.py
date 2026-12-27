"""`STEPS.md` is `skein catalog --format md` of a project that uses every package (T7.1)."""

from __future__ import annotations

import importlib.util
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# They change something outside, and twice is not the same as once.
NOT_SAFE = {
    "call_tool",
    "comment_on_issue",
    "comment_on_merge_request",
    "comment_on_pull_request",
    "move_issue",
    "open_github_issue",
    "open_gitlab_issue",
    "open_issue",
    "open_issue_as",
    "open_merge_request",
    "open_merge_request_into",
    "open_pull_request",
    "open_pull_request_into",
    "post_message",
    "reply_to_message",
    "send_email",
    "send_email_text",
    "send_email_text_with_files",
    "send_email_with_files",
    "send_patch",
    "send_post",
    "upload_file",
}


def load() -> object:
    spec = importlib.util.spec_from_file_location("steps_md", ROOT / "scripts" / "steps_md.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_steps_md_is_up_to_date() -> None:
    module = load()
    expected: str = module.catalog()  # type: ignore[attr-defined]
    actual = (ROOT / "STEPS.md").read_text(encoding="utf-8")
    assert actual == expected, "STEPS.md is out of date: run `uv run python scripts/steps_md.py`"


def registered() -> list[str]:
    """Every step the packages register in their `skein.steps` entry points."""
    names: list[str] = []
    for project in sorted((ROOT / "packages").glob("*/pyproject.toml")):
        data = tomllib.loads(project.read_text())
        names += list(data["project"]["entry-points"]["skein.steps"])
    return sorted(names)


def test_steps_md_lists_every_step_of_every_package_with_an_example_each() -> None:
    text = (ROOT / "STEPS.md").read_text(encoding="utf-8")
    names = [line[4:] for line in text.splitlines() if line.startswith("### ")]
    steps = {
        *registered(),
        "every",
        "every_day",
        "pick",
        "the_line_is_done_again",
        "the_line_is_skipped",
    }  # the core brings four
    assert len(steps) >= 20  # 19 in 0.1.0, then the image and audio steps
    assert len(names) == len(steps)
    for kind in text.split("\n## ")[1:]:  # by name inside each kind: start, then task
        listed = [line[4:] for line in kind.splitlines() if line.startswith("### ")]
        assert listed and listed == sorted(listed)
    sections = {part.partition("\n")[0]: part for part in text.split("\n### ")[1:]}
    assert {name for name, part in sections.items() if "\n- Safe: yes" not in part} == NOT_SAFE
    assert text.count("\n    ") >= len(steps) - 2  # an example line under each step
