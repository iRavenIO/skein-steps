"""Tests of `read_merge_request`."""

from __future__ import annotations

from typing import Any

import pytest

ONE = "  GIVEN the merge request {input.id} of my-group/my-project\n    AS [mr]\n"


@pytest.mark.parametrize("number", [1, "1"])
def test_read_merge_request(project: Any, number: Any) -> None:
    gitlab = project.gitlab()
    run = project.run(ONE, gitlab, inputs={"id": number})
    assert run.status == "passed", run.explain()
    [(name, asked)] = gitlab.calls
    assert name == "get_projects_merge_requests_by_merge_request_iid"
    assert (asked["id"], asked["merge_request_iid"]) == ("my-group/my-project", 1)
    found = run.outputs("mr")
    assert found.pop("file")["$file"].endswith("/merge_request.json")
    assert found == {
        "id": 1,
        "iid": 1,
        "title": "test1",
        "description": "fixed login page css paddings",
        "state": "opened",
        "draft": False,
        "author": "admin",
        "source_branch": "test1",
        "target_branch": "main",
        "labels": ["Community contribution"],
        "sha": "8" * 40,
        "merged_at": "",
        "url": "https://gitlab.example.com/my-group/my-project/-/merge_requests/1",
    }
    [whole] = project.rows(run, "mr")  # everything that GitLab gave
    assert whole["detailed_merge_status"] == "mergeable"


def test_read_merge_request_with_empty_fields(project: Any) -> None:
    answer = {"id": 9, "iid": 2, "title": "T", "description": None, "author": None, "sha": None}
    gitlab = project.gitlab(get_projects_merge_requests_by_merge_request_iid=answer)
    run = project.run(ONE, gitlab, inputs={"id": 2})
    assert run.status == "passed", run.explain()
    found = run.outputs("mr")
    assert (found["description"], found["author"], found["sha"], found["labels"]) == (
        "",
        "",
        "",
        [],
    )


@pytest.mark.parametrize("wrong", ["", "one", "0", "1/notes"])
def test_the_number_of_a_merge_request_is_a_number(project: Any, wrong: str) -> None:
    gitlab = project.gitlab()
    assert project.run(ONE, gitlab, inputs={"id": wrong}).status == "failed"
    assert gitlab.calls == []
