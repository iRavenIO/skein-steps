"""Tests of `open_github_issue`."""

from __future__ import annotations

from typing import Any

ISSUE = (
    "  THEN the issue {input.title} is opened in octo/hello\n"
    '    """\n    {input.text}\n    """\n    AS [issue]\n'
)
BUG = {"title": "The report is empty", "text": "No rows."}


def test_open_github_issue(project: Any) -> None:
    github = project.github()
    run = project.run(ISSUE, github, inputs=BUG)
    assert run.status == "passed", run.explain()
    [(name, sent)] = github.calls
    assert name == "issues_create" and (sent["owner"], sent["repo"]) == ("octo", "hello")
    assert sent["body"] == {"title": "The report is empty", "body": "No rows."}
    assert run.outputs("issue") == {
        "id": 1,
        "number": 1347,
        "url": "https://github.com/octocat/Hello-World/issues/1347",
    }


def test_open_github_issue_without_a_description(project: Any) -> None:
    github = project.github()
    run = project.run("  THEN the issue Empty is opened in octo/hello\n", github)
    assert run.status == "passed", run.explain()
    assert github.calls[0][1]["body"] == {"title": "Empty"}


def test_open_github_issue_once_is_once_for_the_repository_and_the_title(project: Any) -> None:
    line = ISSUE + "    ONCE for this repository and title\n"
    github = project.github()
    first = project.run_again(line, github, BUG)
    again = project.run_again(line, github, {**BUG, "text": "Still none."})
    assert first.outputs("issue") == again.outputs("issue")
    assert len(github.calls) == 1
    project.run_again(line, github, {**BUG, "title": "Another"})
    assert len(github.calls) == 2
