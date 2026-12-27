"""Tests of `read_pull_request`."""

from __future__ import annotations

from typing import Any

import pytest

LINE = "  GIVEN the pull request {input.id} of octo/hello\n    AS [pr]\n"


@pytest.mark.parametrize("number", [1347, "1347"])
def test_read_pull_request(project: Any, number: Any) -> None:
    github = project.github()
    run = project.run(LINE, github, inputs={"id": number})
    assert run.status == "passed", run.explain()
    assert github.calls == [("pulls_get", {"owner": "octo", "repo": "hello", "pull_number": 1347})]
    found = run.outputs("pr")
    assert found.pop("file")["$file"].endswith("/pull_request.json")
    assert found == {
        "id": 1,
        "number": 1347,
        "title": "Amazing new feature",
        "description": "Please pull these awesome changes in!",
        "state": "open",
        "draft": False,
        "author": "octocat",
        "source_branch": "new-topic",
        "target_branch": "master",
        "labels": ["bug"],
        "sha": "6dcb09b5b57875f334f61aebed695e2e4193db5e",
        "merged_at": "",
        "url": "https://github.com/octocat/Hello-World/pull/1347",
    }
    [whole] = project.rows(run, "pr")  # everything that GitHub gave
    assert whole["changed_files"] == 5


def test_a_merged_pull_request_has_the_state_merged(project: Any) -> None:
    """GitHub says `closed` for one that was merged and for one that was not."""
    answer = {"id": 9, "number": 2, "state": "closed", "merged_at": "2026-05-01T08:00:00Z"}
    run = project.run(LINE, project.github(pulls_get=answer), inputs={"id": 2})
    assert run.outputs("pr")["state"] == "merged"
    answer["merged_at"] = ""
    run = project.run(LINE, project.github(pulls_get=answer), inputs={"id": 2})
    assert run.outputs("pr")["state"] == "closed"


def test_read_pull_request_with_empty_fields(project: Any) -> None:
    """The user and the branch of somebody who left GitHub are gone."""
    answer = {"id": 9, "number": 2, "state": "open", "body": None, "user": None, "head": None}
    run = project.run(LINE, project.github(pulls_get=answer), inputs={"id": 2})
    assert run.status == "passed", run.explain()
    found = run.outputs("pr")
    assert (found["description"], found["author"], found["sha"], found["labels"]) == (
        "",
        "",
        "",
        [],
    )


@pytest.mark.parametrize("wrong", ["", "one", "0", "1/files"])
def test_the_number_of_a_pull_request_is_a_number(project: Any, wrong: str) -> None:
    github = project.github()
    assert project.run(LINE, github, inputs={"id": wrong}).status == "failed"
    assert github.calls == []


@pytest.mark.parametrize("wrong", ["", "hello", "octo/hello/pulls", "octo/", "/hello"])
def test_a_repository_is_an_owner_and_a_name(project: Any, wrong: str) -> None:
    github = project.github()
    line = "  GIVEN the pull request 1 of {input.repo}\n"
    run = project.run(line, github, inputs={"repo": wrong})
    assert run.status == "failed" and "repo" in run.explain()
    assert github.calls == []
