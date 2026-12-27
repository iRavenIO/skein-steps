"""Rules of every step that changes something: one try, no commands in a text, no dry run."""

from __future__ import annotations

from typing import Any

import pytest

COMMENT = (
    "  THEN {input.text} is posted as a comment on the merge request 1 of my-group/my-project\n"
    "    AS [comment]\n"
)
ISSUE = (
    "  THEN the issue {input.title} is opened in my-group/my-project\n"
    '    """\n    {input.text}\n    """\n    AS [issue]\n'
)
REQUEST = (
    "  THEN a merge request from {input.branch} is opened in my-group/my-project"
    " with title Fix it\n"
    '    """\n    What it does.\n    """\n    AS [mr]\n'
)
INTO = (
    "  THEN a merge request from fix-1 into release is opened in my-group/my-project"
    " with title Fix it\n    AS [mr]\n"
)
BUG = {"title": "The report is empty", "text": "No rows."}
PROJECT = {"id": 3, "default_branch": "trunk"}


@pytest.mark.parametrize(
    ("text", "sent"),
    [
        ("/merge", "\\/merge"),
        ("Done.\n/close\r\n  /approve now", "Done.\n\\/close\r\n  \\/approve now"),
        ("a/b and 1/2, https://example.com/merge", "a/b and 1/2, https://example.com/merge"),
    ],
)
def test_a_text_gives_gitlab_no_command(project: Any, text: str, sent: str) -> None:
    """GitLab carries out a line such as `/merge` in a comment or a description."""
    gitlab = project.gitlab(get_projects_by_id=PROJECT)
    project.run(COMMENT, gitlab, inputs={"text": text})
    assert gitlab.calls[-1][1]["body"]["body"] == sent
    project.run(ISSUE, gitlab, inputs={"title": "T", "text": text})
    assert gitlab.calls[-1][1]["body"]["description"].splitlines() == sent.splitlines()


@pytest.mark.parametrize(
    ("line", "capability", "inputs"),
    [
        (COMMENT, "post_projects_merge_requests_notes", {"text": "Hi."}),
        (ISSUE, "post_projects_issues", BUG),
        (INTO, "post_projects_merge_requests", {}),
    ],
)
def test_a_change_that_fails_is_not_made_again(
    project: Any, line: str, capability: str, inputs: dict[str, str]
) -> None:
    gitlab = project.gitlab(**{capability: {"$raise": "the connection broke"}})
    run = project.run(line, gitlab, inputs=inputs)
    assert run.status == "failed" and "the connection broke" in run.explain()
    assert len(gitlab.calls) == 1


@pytest.mark.parametrize("line", [COMMENT, ISSUE, REQUEST, INTO])
def test_a_dry_run_changes_nothing(project: Any, line: str) -> None:
    gitlab = project.gitlab()
    run = project.run(line, gitlab, inputs={**BUG, "branch": "b"}, dry_run=True)
    assert run.status == "passed", run.explain()
    assert gitlab.calls == []
