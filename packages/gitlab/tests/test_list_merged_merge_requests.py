"""Tests of `list_merged_merge_requests`."""

from __future__ import annotations

from typing import Any

import pytest

MERGED = (
    "  GIVEN the merge requests of my-group/my-project merged since {input.time}\n    AS [merged]\n"
)
LIST = "get_projects_merge_requests"
FIELDS = {
    "id", "iid", "title", "description", "state", "draft", "author", "source_branch",
    "target_branch", "labels", "sha", "merged_at", "url",
}  # fmt: skip


def merged(iid: int, at: str) -> dict[str, Any]:
    return {"id": 100 + iid, "iid": iid, "title": f"MR {iid}", "state": "merged", "merged_at": at}


def test_list_merged_merge_requests(project: Any) -> None:
    """The oldest first, and only those since the time, whatever the instance does with it."""
    listed = [
        merged(4, "2026-05-03T10:00:00.000Z"),
        merged(3, "2026-05-01T09:00:00.000+02:00"),
        merged(2, "2026-05-01T08:00:00Z"),
    ]
    gitlab = project.gitlab(**{LIST: listed})
    run = project.run(MERGED, gitlab, inputs={"time": "2026-05-01T07:30:00Z"})
    assert run.status == "passed", run.explain()
    [(_, asked)] = gitlab.calls
    assert (asked["state"], asked["merged_after"]) == ("merged", "2026-05-01T07:30:00+00:00")
    assert [row["iid"] for row in project.rows(run, "merged")] == [2, 4]
    found = run.outputs("merged")
    assert found["count"] == 2 and [item["iid"] for item in found["items"]] == [2, 4]
    assert set(found["items"][0]) == FIELDS - {"description"}


@pytest.mark.parametrize("time", ["2026-05-01", "2026-05-01T00:00:00", "2026-05-01T02:00:00+02:00"])
def test_a_time_without_a_zone_is_utc(project: Any, time: str) -> None:
    gitlab = project.gitlab(**{LIST: []})
    run = project.run(MERGED, gitlab, inputs={"time": time})
    assert run.status == "passed", run.explain()
    assert gitlab.calls[0][1]["merged_after"] == "2026-05-01T00:00:00+00:00"
    assert run.outputs("merged")["items"] == [] and project.rows(run, "merged") == []


@pytest.mark.parametrize("wrong", ["", "yesterday"])
def test_a_time_that_is_none_is_refused(project: Any, wrong: str) -> None:
    gitlab = project.gitlab()
    run = project.run(MERGED, gitlab, inputs={"time": wrong})
    assert run.status == "failed" and "time" in run.explain()
    assert gitlab.calls == []


def test_each_merged_merge_request_is_a_pass(project: Any) -> None:
    body = (
        MERGED + "  RUN the review of each [Review]\n\n"
        "  SCENARIO OUTLINE: Review\n"
        "    GIVEN the diff of the merge request {mr.iid} of my-group/my-project\n"
        "      AS [diff]\n\n"
        "    PER [mr] IN {merged.items}\n"
    )
    gitlab = project.gitlab()
    run = project.run(body, gitlab, inputs={"time": "2026-04-01"})
    assert run.status == "passed", run.explain()
    asked = [given["merge_request_iid"] for name, given in gitlab.calls if name.endswith("_diffs")]
    assert asked == [2]
