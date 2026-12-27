"""Tests of `comment_on_issue`."""

from __future__ import annotations

from pathlib import Path
from typing import Any

LINE = "  THEN {input.text} is posted as a comment on the issue EX-1\n    AS [comment]\n"


def test_comment_on_issue(project: Any) -> None:
    jira = project.jira()
    run = project.run(LINE, jira, inputs={"text": "Fixed.\nIt is in 1.2."})
    assert run.status == "passed", run.explain()
    [(name, sent)] = jira.calls
    assert name == "add_comment" and sent["issue_id_or_key"] == "EX-1"
    [paragraph] = sent["body"]["body"]["content"]
    assert [part.get("text") for part in paragraph["content"]] == ["Fixed.", None, "It is in 1.2."]
    assert run.outputs("comment") == {"id": "10001"}


def test_comment_on_issue_refuses_an_empty_text(project: Any) -> None:
    jira = project.jira()
    for empty in ("", " \n "):
        run = project.run(LINE, jira, inputs={"text": empty})
        assert run.status == "failed" and "text" in run.explain()
    assert jira.calls == []


def test_comment_on_issue_that_fails_is_not_sent_again(project: Any) -> None:
    jira = project.jira(add_comment={"$raise": "the connection broke"})
    run = project.run(LINE, jira, inputs={"text": "Fixed."})
    assert run.status == "failed" and "the connection broke" in run.explain()
    assert len(jira.calls) == 1


def test_comment_on_issue_a_dry_run_sends_nothing(project: Any) -> None:
    jira = project.jira()
    run = project.run(LINE, jira, inputs={"text": "Fixed."}, dry_run=True)
    assert run.status == "passed", run.explain()
    assert jira.calls == [] and run.outputs("comment") == {"id": "dry-run"}


def test_two_runs_comment_once_on_each_issue(project: Any) -> None:
    readme = (Path(__file__).parent.parent / "README.md").read_text()
    [_, flow] = [part.partition("```")[0] for part in readme.split("```skein\n")[1:]]
    jira = project.jira()
    for _ in range(2):
        run = project.run_again(flow.partition("\n\n")[2], jira, {"project": "EX"})
        assert run.status == "passed", run.explain()
    assert [name for name, _ in jira.calls].count("add_comment") == 2
