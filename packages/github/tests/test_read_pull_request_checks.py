"""Tests of `read_pull_request_checks`."""

from __future__ import annotations

from typing import Any

import pytest

LINE = "  GIVEN the checks of the pull request 1347 of octo/hello\n    AS [checks]\n"


def checks(*found: tuple[str, str, str | None]) -> dict[str, Any]:
    runs = [
        {
            "id": n,
            "name": name,
            "status": status,
            "conclusion": conclusion,
            "html_url": f"https://x/{n}",
        }
        for n, (name, status, conclusion) in enumerate(found)
    ]
    return {"total_count": len(runs), "check_runs": runs}


def test_read_pull_request_checks(project: Any) -> None:
    github = project.github()
    run = project.run(LINE, github)
    assert run.status == "passed", run.explain()
    assert [name for name, _ in github.calls] == ["pulls_get", "checks_list_for_ref"]
    assert github.calls[1][1]["ref"] == "6dcb09b5b57875f334f61aebed695e2e4193db5e"
    found = run.outputs("checks")
    assert project.rows(run, "checks") == [
        {
            "id": 4,
            "name": "tests",
            "status": "completed",
            "conclusion": "success",
            "url": "https://github.com/octocat/Hello-World/runs/4",
        }
    ]
    del found["file"]
    assert found == {"status": "success", "passed": True, "failed": [], "count": 1}


@pytest.mark.parametrize(
    ("found", "status", "failed"),
    [
        ([], "none", []),
        ([("a", "completed", "success"), ("b", "completed", "skipped")], "success", []),
        ([("a", "completed", "neutral"), ("b", "in_progress", None)], "pending", []),
        ([("a", "completed", "failure"), ("b", "queued", None)], "failure", ["a"]),
        ([("a", "completed", "cancelled"), ("b", "completed", "timed_out")], "failure", ["a", "b"]),
        ([("a", "completed", "a new word")], "failure", ["a"]),
    ],
)
def test_the_status_of_all_checks(
    project: Any, found: list[Any], status: str, failed: list[str]
) -> None:
    run = project.run(LINE, project.github(checks_list_for_ref=checks(*found)))
    assert run.status == "passed", run.explain()
    outputs = run.outputs("checks")
    assert (outputs["status"], outputs["failed"]) == (status, failed)
    assert outputs["passed"] is (status == "success") and outputs["count"] == len(found)
