"""Tests of `open_issue`."""

from __future__ import annotations

from typing import Any

import pytest

LINE = (
    "  THEN the issue {input.summary} is opened in {input.project}\n"
    '    """\n    {input.text}\n\n    Seen by the nightly run.\n    """\n'
    "    AS [issue]\n"
)
BUG = {"summary": "The report is empty", "project": "EX", "text": "No rows."}


def paragraph(text: str) -> dict[str, Any]:
    return {"type": "paragraph", "content": [{"type": "text", "text": text}]}


def test_open_issue(project: Any) -> None:
    jira = project.jira()
    run = project.run(LINE, jira, inputs=BUG)
    assert run.status == "passed", run.explain()
    [(name, sent)] = jira.calls
    assert name == "create_issue"
    assert sent["body"] == {
        "fields": {
            "project": {"key": "EX"},
            "summary": "The report is empty",
            "issuetype": {"name": "Task"},
            "description": {
                "type": "doc",
                "version": 1,
                "content": [paragraph("No rows."), paragraph("Seen by the nightly run.")],
            },
        }
    }
    assert run.outputs("issue") == {"key": "EX-3", "id": "10004"}


def test_open_issue_without_a_description(project: Any) -> None:
    jira = project.jira()
    run = project.run("  THEN the issue Empty report is opened in EX\n", jira)
    assert run.status == "passed", run.explain()
    assert "description" not in jira.calls[0][1]["body"]["fields"]


@pytest.mark.parametrize("empty", ["summary", "project"])
def test_open_issue_refuses_an_empty_value(project: Any, empty: str) -> None:
    jira = project.jira()
    run = project.run(LINE, jira, inputs={**BUG, empty: ""})
    assert run.status == "failed" and empty in run.explain()
    assert jira.calls == []


def test_open_issue_once_is_once_for_the_project_and_the_summary(project: Any) -> None:
    line = LINE + "    ONCE for this project and summary\n"
    jira = project.jira()
    first = project.run_again(line, jira, BUG)
    again = project.run_again(line, jira, {**BUG, "text": "Still no rows."})
    assert first.outputs("issue") == again.outputs("issue") == {"key": "EX-3", "id": "10004"}
    assert len(jira.calls) == 1
    project.run_again(line, jira, {**BUG, "project": "OPS"})
    assert len(jira.calls) == 2


def test_open_issue_with_a_lost_answer_is_not_opened_by_a_later_run(project: Any) -> None:
    line = LINE + "    ONCE for this project and summary\n"
    lost = project.jira(create_issue={"$raise": "the connection broke"})
    run = project.run_again(line, lost, BUG)
    assert run.status == "failed" and "interrupted" in run.explain()
    assert len(lost.calls) == 1
    jira = project.jira()
    run = project.run_again(line, jira, BUG)
    assert run.status == "failed" and "interrupted" in run.explain()
    assert jira.calls == []


def test_open_issue_a_dry_run_opens_nothing(project: Any) -> None:
    jira = project.jira()
    run = project.run(LINE, jira, inputs=BUG, dry_run=True)
    assert run.status == "passed", run.explain()
    assert jira.calls == [] and run.outputs("issue") == {"key": "dry-run", "id": "dry-run"}
