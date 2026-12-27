"""Tests of `search_issues`."""

from __future__ import annotations

from typing import Any

LINE = "  GIVEN the issues matching project = EX AND status != Done\n    AS [found]\n"
SEARCH = "search_and_reconsile_issues_using_jql"


def test_search_issues(project: Any) -> None:
    jira = project.jira()
    run = project.run(LINE, jira)
    assert run.status == "passed", run.explain()
    [(name, asked)] = jira.calls
    assert name == SEARCH and asked["jql"] == "project = EX AND status != Done"
    # Without the names of the fields, Jira gives only ids.
    assert {"summary", "status", "description", "issuetype"} <= set(asked["fields"])
    rows = project.rows(run, "found")
    assert [(row["key"], row["summary"], row["status"]) for row in rows] == [
        ("EX-1", "The report is empty on Mondays", "In Progress"),
        ("EX-2", "Add the totals to the report", "To Do"),
    ]
    assert set(rows[0]) == {
        "key", "summary", "description", "status", "type", "labels", "assignee"
    }  # fmt: skip
    assert run.outputs("found")["count"] == 2


def test_each_issue_that_was_found_is_a_pass(project: Any) -> None:
    body = (
        LINE + "  RUN the reading of each [Read]\n    AS [done]\n\n"
        "  SCENARIO OUTLINE: Read\n"
        "    GIVEN the issue {issue.key}\n      AS [one]\n"
        "    RETURN {one.key}\n\n"
        "    PER [issue] IN {found.file}\n"
    )
    jira = project.jira()
    run = project.run(body, jira)
    assert run.status == "passed", run.explain()
    assert [given["issue_id_or_key"] for name, given in jira.calls if name == "get_issue"] == [
        "EX-1",
        "EX-2",
    ]


def test_search_issues_that_finds_none(project: Any) -> None:
    run = project.run(LINE, project.jira(**{SEARCH: {"isLast": True, "issues": []}}))
    assert run.status == "passed", run.explain()
    assert run.outputs("found")["count"] == 0 and project.rows(run, "found") == []


def test_search_issues_runs_in_a_dry_run(project: Any) -> None:
    run = project.run(LINE, project.jira(), dry_run=True)
    assert run.status == "passed", run.explain()
    assert run.outputs("found")["count"] == 2
