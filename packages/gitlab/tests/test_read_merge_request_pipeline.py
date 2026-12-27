"""Tests of `read_merge_request_pipeline`."""

from __future__ import annotations

from typing import Any

PIPELINE = "  GIVEN the pipeline of the merge request 1 of my-group/my-project\n    AS [pipeline]\n"


def test_read_merge_request_pipeline(project: Any) -> None:
    gitlab = project.gitlab()
    run = project.run(PIPELINE, gitlab)
    assert run.status == "passed", run.explain()
    assert [name for name, _ in gitlab.calls] == ["get_projects_merge_requests_pipelines"]
    assert run.outputs("pipeline") == {
        "id": 77,
        "status": "success",
        "passed": True,
        "url": "https://gitlab.example.com/my-group/my-project/-/pipelines/77",
    }


def test_read_merge_request_pipeline_takes_the_newest(project: Any) -> None:
    listed = [{"id": n, "status": s, "web_url": f"https://x/{n}"} for n, s in
              ((5, "success"), (9, "failed"), (7, "success"))]  # fmt: skip
    run = project.run(PIPELINE, project.gitlab(get_projects_merge_requests_pipelines=listed))
    assert run.outputs("pipeline") == {
        "id": 9, "status": "failed", "passed": False, "url": "https://x/9"
    }  # fmt: skip


def test_a_merge_request_without_a_pipeline_has_not_passed(project: Any) -> None:
    run = project.run(PIPELINE, project.gitlab(get_projects_merge_requests_pipelines=[]))
    assert run.status == "passed", run.explain()
    assert run.outputs("pipeline") == {"id": 0, "status": "none", "passed": False, "url": ""}
