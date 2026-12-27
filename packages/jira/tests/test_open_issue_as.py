"""Tests of `open_issue_as`."""

from __future__ import annotations

from typing import Any

LINE = (
    "  THEN the issue {input.summary} is opened in EX as {input.type}\n"
    '    """\n    No rows.\n    """\n'
    "    AS [issue]\n"
)
BUG = {"summary": "Use rows as columns", "type": "Bug"}


def test_open_issue_as(project: Any) -> None:
    jira = project.jira()
    run = project.run(LINE, jira, inputs=BUG)
    assert run.status == "passed", run.explain()
    [(name, sent)] = jira.calls
    assert name == "create_issue"
    fields = sent["body"]["fields"]
    assert fields["issuetype"] == {"name": "Bug"} and fields["project"] == {"key": "EX"}
    assert fields["summary"] == "Use rows as columns" and fields["description"]["content"]
    assert run.outputs("issue") == {"key": "EX-3", "id": "10004"}


def test_open_issue_as_once_is_once_for_the_project_and_the_summary(project: Any) -> None:
    line = LINE + "    ONCE for this project and summary\n"
    jira = project.jira()
    for kind in ("Bug", "Story"):
        run = project.run_again(line, jira, {**BUG, "type": kind})
        assert run.status == "passed", run.explain()
    assert len(jira.calls) == 1


def test_open_issue_as_a_dry_run_opens_nothing(project: Any) -> None:
    jira = project.jira()
    run = project.run(LINE, jira, inputs=BUG, dry_run=True)
    assert run.status == "passed", run.explain()
    assert jira.calls == [] and run.outputs("issue") == {"key": "dry-run", "id": "dry-run"}
