"""Rules of every step that changes something: one try, the text as it is, no dry run."""

from __future__ import annotations

from typing import Any

import pytest

COMMENT = (
    "  THEN {input.text} is posted as a comment on the pull request 1 of octo/hello\n"
    "    AS [comment]\n"
)
ISSUE = (
    "  THEN the issue {input.title} is opened in octo/hello\n"
    '    """\n    {input.text}\n    """\n    AS [issue]\n'
)
REQUEST = (
    "  THEN a pull request from {input.branch} is opened in octo/hello"
    " with title Fix it\n"
    '    """\n    What it does.\n    """\n    AS [pr]\n'
)
INTO = (
    "  THEN a pull request from fix-1 into release is opened in octo/hello"
    " with title Fix it\n    AS [pr]\n"
)
BUG = {"title": "The report is empty", "text": "No rows."}
REPO = {"id": 3, "default_branch": "trunk"}


def test_a_text_goes_out_as_it_is(project: Any) -> None:
    text = "Done, *really*.\n/close is no command of GitHub"
    github = project.github()
    project.run(COMMENT, github, inputs={"text": text})
    assert github.calls[-1][1]["body"] == {"body": text}
    project.run(ISSUE, github, inputs={"title": "T", "text": text})
    assert github.calls[-1][1]["body"] == {"title": "T", "body": text}


@pytest.mark.parametrize(
    ("line", "capability", "inputs"),
    [
        (COMMENT, "issues_create_comment", {"text": "Hi."}),
        (ISSUE, "issues_create", BUG),
        (INTO, "pulls_create", {}),
    ],
)
def test_a_change_that_fails_is_not_made_again(
    project: Any, line: str, capability: str, inputs: dict[str, str]
) -> None:
    github = project.github(**{capability: {"$raise": "the connection broke"}})
    run = project.run(line, github, inputs=inputs)
    assert run.status == "failed" and "the connection broke" in run.explain()
    assert len(github.calls) == 1


@pytest.mark.parametrize("line", [COMMENT, ISSUE, REQUEST, INTO])
def test_a_dry_run_changes_nothing(project: Any, line: str) -> None:
    github = project.github()
    run = project.run(line, github, inputs={**BUG, "branch": "b"}, dry_run=True)
    assert run.status == "passed", run.explain()
    assert github.calls == []
