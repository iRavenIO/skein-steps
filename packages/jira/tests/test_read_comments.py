"""Tests of `read_comments`."""

from __future__ import annotations

from typing import Any

LINE = "  GIVEN the comments of the issue EX-1\n    AS [comments]\n"


def test_read_comments(project: Any) -> None:
    jira = project.jira()
    run = project.run(LINE, jira)
    assert run.status == "passed", run.explain()
    [(name, asked)] = jira.calls
    assert name == "get_comments" and asked["issue_id_or_key"] == "EX-1"
    assert asked["order_by"] == "created"
    assert project.rows(run, "comments") == [
        {
            "id": "10000",
            "author": "Emma Richards",
            "text": "It happened again this week.",
            "created": "2026-04-13T10:30:00.000+0000",
        }
    ]
    assert run.outputs("comments")["count"] == 1


def test_read_comments_of_somebody_unknown(project: Any) -> None:
    """Jira leaves out the author of an anonymous comment."""
    comment = {"id": "1", "body": None, "created": "2026-04-13T10:30:00.000+0000"}
    run = project.run(LINE, project.jira(get_comments={"comments": [comment]}))
    assert run.status == "passed", run.explain()
    [row] = project.rows(run, "comments")
    assert (row["author"], row["text"]) == ("", "")


def test_read_comments_runs_in_a_dry_run(project: Any) -> None:
    run = project.run(LINE, project.jira(), dry_run=True)
    assert run.status == "passed", run.explain()
    assert run.outputs("comments")["count"] == 1
