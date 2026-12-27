"""Tests of `open_merge_request_into`."""

from __future__ import annotations

from typing import Any

INTO = (
    "  THEN a merge request from fix-1 into release is opened in my-group/my-project"
    " with title Fix it\n    AS [mr]\n"
)


def test_open_merge_request_into_a_branch(project: Any) -> None:
    gitlab = project.gitlab()
    run = project.run(INTO, gitlab)
    assert run.status == "passed", run.explain()
    [(name, sent)] = gitlab.calls
    assert name == "post_projects_merge_requests"
    assert sent["body"] == {
        "source_branch": "fix-1", "target_branch": "release", "title": "Fix it"
    }  # fmt: skip
