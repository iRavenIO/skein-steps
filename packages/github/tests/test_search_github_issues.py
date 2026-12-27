"""Tests of `search_github_issues`."""

from __future__ import annotations

from typing import Any

LINE = "  GIVEN the issues of octo/hello matching {input.query}\n    AS [found]\n"
SEARCH = "search_issues_and_pull_requests"


def test_search_github_issues(project: Any) -> None:
    github = project.github()
    run = project.run(LINE, github, inputs={"query": "bug is:open"})
    assert run.status == "passed", run.explain()
    [(name, asked)] = github.calls
    assert name == SEARCH and asked["q"] == "repo:octo/hello is:issue bug is:open"
    assert project.rows(run, "found") == [
        {
            "id": 1,
            "number": 1347,
            "title": "Found a bug",
            "description": "I'm having a problem with this.",
            "state": "open",
            "author": "octocat",
            "labels": ["bug"],
            "url": "https://github.com/octocat/Hello-World/issues/1347",
        }
    ]
    outputs = run.outputs("found")
    assert outputs["count"] == 1 and outputs["complete"] is True


def test_a_search_that_github_cut_short_says_so(project: Any) -> None:
    answer = {"total_count": 0, "incomplete_results": True, "items": []}
    run = project.run(LINE, project.github(**{SEARCH: answer}), inputs={"query": "x"})
    assert run.status == "passed", run.explain()
    outputs = run.outputs("found")
    assert outputs["count"] == 0 and outputs["complete"] is False
    assert project.rows(run, "found") == []


def test_search_github_issues_without_a_query_is_refused(project: Any) -> None:
    github = project.github()
    assert project.run(LINE, github, inputs={"query": ""}).status == "failed"
    assert github.calls == []
