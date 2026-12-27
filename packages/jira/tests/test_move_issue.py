"""Tests of `move_issue`."""

from __future__ import annotations

from typing import Any

import pytest

LINE = "  THEN the issue EX-1 is moved to {input.status}\n    AS [moved]\n"


@pytest.mark.parametrize("status", ["Done", "done"])
def test_move_issue(project: Any, status: str) -> None:
    jira = project.jira()
    run = project.run(LINE, jira, inputs={"status": status})
    assert run.status == "passed", run.explain()
    assert [name for name, _ in jira.calls] == ["get_issue", "get_transitions", "do_transition"]
    assert jira.calls[-1][1]["body"] == {"transition": {"id": "31"}}
    assert {given["issue_id_or_key"] for _, given in jira.calls} == {"EX-1"}
    assert run.outputs("moved") == {"status": "Done", "moved": True}


def test_move_issue_that_is_there_already_does_nothing(project: Any) -> None:
    jira = project.jira()
    run = project.run(LINE, jira, inputs={"status": "in progress"})
    assert run.status == "passed", run.explain()
    assert [name for name, _ in jira.calls] == ["get_issue"]
    assert run.outputs("moved") == {"status": "In Progress", "moved": False}


def test_move_issue_by_the_status_and_not_by_the_name_of_the_transition(project: Any) -> None:
    ways = [
        {"id": "1", "name": "Done", "to": {"name": "Archived"}},
        {"id": "2", "name": "Finish", "to": {"name": "Done"}},
    ]
    jira = project.jira(get_transitions={"transitions": ways})
    run = project.run(LINE, jira, inputs={"status": "Done"})
    assert run.status == "passed", run.explain()
    assert jira.calls[-1][1]["body"] == {"transition": {"id": "2"}}


def test_move_issue_to_a_status_it_cannot_reach_names_the_others(project: Any) -> None:
    jira = project.jira()
    run = project.run(LINE, jira, inputs={"status": "Blocked"})
    assert run.status == "failed"
    assert "EX-1 cannot move from In Progress to Blocked" in run.explain()
    assert "To Do, Done" in run.explain()
    assert "do_transition" not in [name for name, _ in jira.calls]


def test_move_issue_that_fails_is_not_made_again(project: Any) -> None:
    jira = project.jira(do_transition={"$raise": "the connection broke"})
    run = project.run(LINE, jira, inputs={"status": "Done"})
    assert run.status == "failed" and "the connection broke" in run.explain()
    assert [name for name, _ in jira.calls].count("do_transition") == 1


def test_move_issue_a_dry_run_moves_nothing(project: Any) -> None:
    jira = project.jira()
    run = project.run(LINE, jira, inputs={"status": "Done"}, dry_run=True)
    assert run.status == "passed", run.explain()
    assert jira.calls == []


@pytest.mark.parametrize("read", ["get_issue", "get_transitions"])
def test_move_issue_with_a_lost_read_is_moved_by_a_later_run(project: Any, read: str) -> None:
    """Nothing was changed, so the record of ONCE goes."""
    line = LINE + "    ONCE for the release {input.id}\n"
    inputs = {"status": "Done", "id": "1.2"}
    lost = project.jira(**{read: {"$raise": "the connection broke"}})
    run = project.run_again(line, lost, inputs)
    assert run.status == "failed" and "interrupted" not in run.explain()
    jira = project.jira()
    run = project.run_again(line, jira, inputs)
    assert run.status == "passed", run.explain()
    assert jira.calls[-1][0] == "do_transition"
