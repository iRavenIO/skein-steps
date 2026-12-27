"""Tests of `list_open_merge_requests`."""

from __future__ import annotations

from typing import Any

OPEN = "  GIVEN the open merge requests of my-group/my-project\n    AS [open]\n"
LIST = "get_projects_merge_requests"
FIELDS = {
    "id", "iid", "title", "description", "state", "draft", "author", "source_branch",
    "target_branch", "labels", "sha", "merged_at", "url",
}  # fmt: skip


def test_list_open_merge_requests(project: Any) -> None:
    listed = project.gitlab().get_projects_merge_requests("x")
    gitlab = project.gitlab(**{LIST: listed[:1]})
    run = project.run(OPEN, gitlab)
    assert run.status == "passed", run.explain()
    [(name, asked)] = gitlab.calls
    assert name == LIST and (asked["id"], asked["state"]) == ("my-group/my-project", "opened")
    [row] = project.rows(run, "open")
    assert set(row) == FIELDS and row["iid"] == 1
    assert run.outputs("open")["count"] == 1
