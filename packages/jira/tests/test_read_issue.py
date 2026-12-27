"""Tests of `read_issue`."""

from __future__ import annotations

from typing import Any

LINE = "  GIVEN the issue {input.key}\n    AS [issue]\n"


def test_read_issue(project: Any) -> None:
    jira = project.jira()
    run = project.run(LINE, jira, inputs={"key": "EX-1"})
    assert run.status == "passed", run.explain()
    [(name, asked)] = jira.calls
    assert name == "get_issue" and asked["issue_id_or_key"] == "EX-1"
    found = run.outputs("issue")
    assert found.pop("file")["$file"].endswith("/issue.json")
    assert found == {
        "key": "EX-1",
        "summary": "The report is empty on Mondays",
        "description": "The weekly report has no rows when it runs on a Monday.",
        "status": "In Progress",
        "type": "Bug",
        "labels": ["reports"],
        "assignee": "Mia Krystof",
    }
    [whole] = project.rows(run, "issue")  # everything that Jira gave
    assert whole["fields"]["priority"]["name"] == "Medium"


def test_read_issue_with_empty_fields(project: Any) -> None:
    fields = {"summary": "S", "description": None, "assignee": None, "status": {"name": "To Do"}}
    jira = project.jira(get_issue={"key": "EX-2", "fields": fields})
    run = project.run(LINE, jira, inputs={"key": "EX-2"})
    assert run.status == "passed", run.explain()
    found = run.outputs("issue")
    assert (found["description"], found["assignee"], found["type"]) == ("", "", "")
    assert found["labels"] == []


def test_read_issue_without_a_key_is_refused(project: Any) -> None:
    jira = project.jira()
    assert project.run(LINE, jira, inputs={"key": ""}).status == "failed"
    assert jira.calls == []


def test_read_issue_runs_in_a_dry_run(project: Any) -> None:
    run = project.run(LINE, project.jira(), inputs={"key": "EX-1"}, dry_run=True)
    assert run.status == "passed", run.explain()
    assert run.outputs("issue")["status"] == "In Progress"
