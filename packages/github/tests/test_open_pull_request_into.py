"""Tests of `open_pull_request_into`."""

from __future__ import annotations

from typing import Any

INTO = (
    "  THEN a pull request from fix-1 into release is opened in octo/hello"
    " with title Fix it\n    AS [pr]\n"
)


def test_open_pull_request_into_a_branch(project: Any) -> None:
    github = project.github()
    run = project.run(INTO, github)
    assert run.status == "passed", run.explain()
    [(name, sent)] = github.calls
    assert name == "pulls_create"
    assert sent["body"] == {
        "head": "fix-1", "base": "release", "title": "Fix it"
    }  # fmt: skip
