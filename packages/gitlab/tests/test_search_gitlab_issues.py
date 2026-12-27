"""Tests of `search_gitlab_issues`."""

from __future__ import annotations

from typing import Any

LINE = "  GIVEN the issues of my-group/my-project matching {input.query}\n    AS [found]\n"


def test_search_gitlab_issues(project: Any) -> None:
    gitlab = project.gitlab()
    run = project.run(LINE, gitlab, inputs={"query": "empty report"})
    assert run.status == "passed", run.explain()
    [(name, asked)] = gitlab.calls
    assert name == "get_projects_issues"
    assert (asked["id"], asked["search"]) == ("my-group/my-project", "empty report")
    assert project.rows(run, "found") == [
        {
            "id": 76,
            "iid": 6,
            "title": "Consequatur vero maxime deserunt laboriosam est voluptas dolorem.",
            "description": "Ratione dolores corrupti mollitia soluta quia.",
            "state": "opened",
            "author": "admin",
            "labels": ["foo", "bar"],
            "url": "https://gitlab.example.com/my-group/my-project/-/issues/6",
        }
    ]
    assert run.outputs("found")["count"] == 1


def test_search_gitlab_issues_that_finds_none(project: Any) -> None:
    run = project.run(LINE, project.gitlab(get_projects_issues=[]), inputs={"query": "x"})
    assert run.status == "passed", run.explain()
    assert run.outputs("found")["count"] == 0 and project.rows(run, "found") == []


def test_search_gitlab_issues_without_a_query_is_refused(project: Any) -> None:
    gitlab = project.gitlab()
    assert project.run(LINE, gitlab, inputs={"query": ""}).status == "failed"
    assert gitlab.calls == []
