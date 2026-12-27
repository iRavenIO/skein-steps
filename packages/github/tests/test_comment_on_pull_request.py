"""Tests of `comment_on_pull_request`."""

from __future__ import annotations

from pathlib import Path
from typing import Any

COMMENT = (
    "  THEN {input.text} is posted as a comment on the pull request 1 of octo/hello\n"
    "    AS [comment]\n"
)


def test_comment_on_pull_request(project: Any) -> None:
    github = project.github()
    run = project.run(COMMENT, github, inputs={"text": "Looks *good*.\nThank you."})
    assert run.status == "passed", run.explain()
    [(name, sent)] = github.calls
    assert name == "issues_create_comment"
    assert (sent["owner"], sent["repo"], sent["issue_number"]) == ("octo", "hello", 1)
    assert sent["body"] == {"body": "Looks *good*.\nThank you."}
    assert run.outputs("comment") == {"id": 1}


def test_a_comment_without_text_is_refused(project: Any) -> None:
    github = project.github()
    run = project.run(COMMENT, github, inputs={"text": " \n"})
    assert run.status == "failed" and "text" in run.explain()
    assert github.calls == []


def test_two_runs_comment_once_on_each_pull_request(project: Any) -> None:
    readme = (Path(__file__).parent.parent / "README.md").read_text()
    [_, flow] = [part.partition("```")[0] for part in readme.split("```skein\n")[1:]]
    github = project.github()
    for _ in range(2):
        inputs = {"repo": "octo/hello", "since": "2026-01-01"}
        run = project.run_again(flow.partition("\n\n")[2], github, inputs)
        assert run.status == "passed", run.explain()
    sent = [name for name, _ in github.calls if name.startswith("issues_")]
    assert sent == ["issues_create_comment"]
