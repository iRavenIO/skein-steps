"""Tests of `open_pull_request`."""

from __future__ import annotations

from typing import Any

REQUEST = (
    "  THEN a pull request from {input.branch} is opened in octo/hello"
    " with title Fix it\n"
    '    """\n    What it does.\n    """\n    AS [pr]\n'
)
REPO = {"id": 3, "default_branch": "trunk"}


def test_open_pull_request_goes_to_the_default_branch(project: Any) -> None:
    github = project.github(repos_get=REPO)
    run = project.run(REQUEST, github, inputs={"branch": "fix-1"})
    assert run.status == "passed", run.explain()
    assert [name for name, _ in github.calls] == [
        "repos_get",
        "pulls_create",
    ]
    assert (github.calls[1][1]["owner"], github.calls[1][1]["repo"]) == ("octo", "hello")
    assert github.calls[1][1]["body"] == {
        "head": "fix-1",
        "base": "trunk",
        "title": "Fix it",
        "body": "What it does.",
    }
    assert run.outputs("pr") == {
        "id": 1,
        "number": 1347,
        "url": "https://github.com/octocat/Hello-World/pull/1347",
    }


def test_a_repository_without_a_default_branch_fails(project: Any) -> None:
    github = project.github(repos_get={"id": 3, "default_branch": None})
    run = project.run(REQUEST, github, inputs={"branch": "fix-1"})
    assert run.status == "failed" and "default branch" in run.explain()
    assert len(github.calls) == 1


def test_a_lost_read_leaves_the_line_free(project: Any) -> None:
    """Nothing was opened, so a later run opens it."""
    line = REQUEST + "    ONCE for this branch\n"
    lost = project.github(repos_get={"$raise": "the connection broke"})
    run = project.run_again(line, lost, {"branch": "fix-1"})
    assert run.status == "failed" and "interrupted" not in run.explain()
    github = project.github(repos_get=REPO)
    run = project.run_again(line, github, {"branch": "fix-1"})
    assert run.status == "passed", run.explain()
    assert github.calls[-1][0] == "pulls_create"


def test_a_lost_answer_keeps_a_later_run_from_opening_it_again(project: Any) -> None:
    line = REQUEST + "    ONCE for this branch\n"
    lost = project.github(repos_get=REPO, pulls_create={"$raise": "the connection broke"})
    run = project.run_again(line, lost, {"branch": "fix-1"})
    assert run.status == "failed" and "interrupted" in run.explain()
    github = project.github(repos_get=REPO)
    assert project.run_again(line, github, {"branch": "fix-1"}).status == "failed"
    assert github.calls == []
