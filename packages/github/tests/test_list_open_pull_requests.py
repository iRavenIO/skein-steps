"""Tests of `list_open_pull_requests`."""

from __future__ import annotations

from typing import Any

LINE = "  GIVEN the open pull requests of octo/hello\n    AS [open]\n"


def test_list_open_pull_requests(project: Any) -> None:
    listed = project.github().pulls_list("x", "y")
    github = project.github(pulls_list=listed[:1])
    run = project.run(LINE, github)
    assert run.status == "passed", run.explain()
    [(name, asked)] = github.calls
    assert name == "pulls_list"
    assert (asked["owner"], asked["repo"], asked["state"]) == ("octo", "hello", "open")
    [row] = project.rows(run, "open")
    assert row["number"] == 1347 and row["description"]
    assert run.outputs("open")["count"] == 1
