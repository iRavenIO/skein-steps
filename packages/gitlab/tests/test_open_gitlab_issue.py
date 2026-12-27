"""Tests of `open_gitlab_issue`."""

from __future__ import annotations

from typing import Any

ISSUE = (
    "  THEN the issue {input.title} is opened in my-group/my-project\n"
    '    """\n    {input.text}\n    """\n    AS [issue]\n'
)
BUG = {"title": "The report is empty", "text": "No rows."}


def test_open_gitlab_issue(project: Any) -> None:
    gitlab = project.gitlab()
    run = project.run(ISSUE, gitlab, inputs=BUG)
    assert run.status == "passed", run.explain()
    [(name, sent)] = gitlab.calls
    assert name == "post_projects_issues" and sent["id"] == "my-group/my-project"
    assert sent["body"] == {"title": "The report is empty", "description": "No rows."}
    assert run.outputs("issue") == {
        "id": 76,
        "iid": 6,
        "url": "https://gitlab.example.com/my-group/my-project/-/issues/6",
    }


def test_open_gitlab_issue_without_a_description(project: Any) -> None:
    gitlab = project.gitlab()
    run = project.run("  THEN the issue Empty is opened in my-group/my-project\n", gitlab)
    assert run.status == "passed", run.explain()
    assert gitlab.calls[0][1]["body"] == {"title": "Empty"}


def test_open_gitlab_issue_once_is_once_for_the_project_and_the_title(project: Any) -> None:
    line = ISSUE + "    ONCE for this project and title\n"
    gitlab = project.gitlab()
    first = project.run_again(line, gitlab, BUG)
    again = project.run_again(line, gitlab, {**BUG, "text": "Still none."})
    assert first.outputs("issue") == again.outputs("issue")
    assert len(gitlab.calls) == 1
    project.run_again(line, gitlab, {**BUG, "title": "Another"})
    assert len(gitlab.calls) == 2
