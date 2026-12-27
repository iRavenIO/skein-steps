"""Tests of `open_merge_request`."""

from __future__ import annotations

from typing import Any

REQUEST = (
    "  THEN a merge request from {input.branch} is opened in my-group/my-project"
    " with title Fix it\n"
    '    """\n    What it does.\n    """\n    AS [mr]\n'
)
PROJECT = {"id": 3, "default_branch": "trunk"}


def test_open_merge_request_goes_to_the_default_branch(project: Any) -> None:
    gitlab = project.gitlab(get_projects_by_id=PROJECT)
    run = project.run(REQUEST, gitlab, inputs={"branch": "fix-1"})
    assert run.status == "passed", run.explain()
    assert [name for name, _ in gitlab.calls] == [
        "get_projects_by_id",
        "post_projects_merge_requests",
    ]
    assert gitlab.calls[1][1]["id"] == "my-group/my-project"
    assert gitlab.calls[1][1]["body"] == {
        "source_branch": "fix-1",
        "target_branch": "trunk",
        "title": "Fix it",
        "description": "What it does.",
    }
    assert run.outputs("mr") == {
        "id": 1,
        "iid": 1,
        "url": "https://gitlab.example.com/my-group/my-project/-/merge_requests/1",
    }


def test_a_project_without_a_default_branch_fails(project: Any) -> None:
    gitlab = project.gitlab(get_projects_by_id={"id": 3, "default_branch": None})
    run = project.run(REQUEST, gitlab, inputs={"branch": "fix-1"})
    assert run.status == "failed" and "default branch" in run.explain()
    assert len(gitlab.calls) == 1


def test_a_lost_read_leaves_the_line_free(project: Any) -> None:
    """Nothing was opened, so a later run opens it."""
    line = REQUEST + "    ONCE for this branch\n"
    lost = project.gitlab(get_projects_by_id={"$raise": "the connection broke"})
    run = project.run_again(line, lost, {"branch": "fix-1"})
    assert run.status == "failed" and "interrupted" not in run.explain()
    gitlab = project.gitlab(get_projects_by_id=PROJECT)
    run = project.run_again(line, gitlab, {"branch": "fix-1"})
    assert run.status == "passed", run.explain()
    assert gitlab.calls[-1][0] == "post_projects_merge_requests"


def test_a_lost_answer_keeps_a_later_run_from_opening_it_again(project: Any) -> None:
    line = REQUEST + "    ONCE for this branch\n"
    lost = project.gitlab(
        get_projects_by_id=PROJECT, post_projects_merge_requests={"$raise": "the connection broke"}
    )
    run = project.run_again(line, lost, {"branch": "fix-1"})
    assert run.status == "failed" and "interrupted" in run.explain()
    gitlab = project.gitlab(get_projects_by_id=PROJECT)
    assert project.run_again(line, gitlab, {"branch": "fix-1"}).status == "failed"
    assert gitlab.calls == []
