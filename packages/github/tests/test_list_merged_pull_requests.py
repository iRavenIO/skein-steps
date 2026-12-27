"""Tests of `list_merged_pull_requests`."""

from __future__ import annotations

from typing import Any

import pytest

LINE = "  GIVEN the pull requests of octo/hello merged since {input.time}\n    AS [merged]\n"


def closed(number: int, updated: str, merged: str | None = "") -> dict[str, Any]:
    """One that was merged when it was updated last, unless `merged` says something else."""
    at = updated if merged == "" else merged
    return {
        "id": 100 + number,
        "number": number,
        "title": f"PR {number}",
        "state": "closed",
        "body": "What it does.",
        "updated_at": updated,
        "merged_at": at,
    }


def test_list_merged_pull_requests(project: Any) -> None:
    """The oldest first, only those since the time, and none that was closed without a merge."""
    listed = [
        closed(5, "2026-05-04T10:00:00Z", merged="2026-04-01T10:00:00Z"),  # a late comment
        closed(6, "2026-05-03T11:00:00Z", merged=None),
        closed(4, "2026-05-03T10:00:00Z"),
        closed(2, "2026-05-01T08:00:00Z"),
        closed(3, "2026-05-01T07:00:00Z"),
    ]
    github = project.github(pulls_list=listed)
    run = project.run(LINE, github, inputs={"time": "2026-05-01T07:30:00Z"})
    assert run.status == "passed", run.explain()
    [(name, asked)] = github.calls
    assert name == "pulls_list" and (asked["owner"], asked["repo"]) == ("octo", "hello")
    assert (asked["state"], asked["sort"], asked["direction"]) == ("closed", "updated", "desc")
    rows = project.rows(run, "merged")
    assert [row["number"] for row in rows] == [2, 4]
    assert rows[0]["state"] == "merged" and rows[0]["description"]
    outputs = run.outputs("merged")
    assert outputs["count"] == 2 and [item["number"] for item in outputs["items"]] == [2, 4]
    assert set(outputs["items"][0]) == set(rows[0]) - {"description"}


def test_the_pages_are_read_until_one_is_older(project: Any) -> None:
    """Not the whole history, and one that moved to the next page meanwhile counts once."""
    first = [closed(n, "2026-05-03T10:00:00Z") for n in range(200, 100, -1)]
    second = [first[-1]] + [closed(n, "2026-04-01T10:00:00Z") for n in range(99, 0, -1)]
    github = project.github(pulls_list={"$sequence": [first, second]})
    run = project.run(LINE, github, inputs={"time": "2026-05-01"})
    assert run.status == "passed", run.explain()
    assert [asked["page"] for _, asked in github.calls] == [1, 2]
    assert run.outputs("merged")["count"] == 100


@pytest.mark.parametrize("time", ["2026-05-01", "2026-05-01T00:00:00", "2026-05-01T02:00:00+02:00"])
def test_a_time_without_a_zone_is_utc(project: Any, time: str) -> None:
    listed = [closed(2, "2026-05-01T00:00:00Z"), closed(1, "2026-04-30T23:59:59Z")]
    run = project.run(LINE, project.github(pulls_list=listed), inputs={"time": time})
    assert run.status == "passed", run.explain()
    assert [item["number"] for item in run.outputs("merged")["items"]] == [2]


@pytest.mark.parametrize("wrong", ["", "yesterday"])
def test_a_time_that_is_none_is_refused(project: Any, wrong: str) -> None:
    github = project.github()
    run = project.run(LINE, github, inputs={"time": wrong})
    assert run.status == "failed" and "time" in run.explain()
    assert github.calls == []


def test_each_merged_pull_request_is_a_pass(project: Any) -> None:
    body = (
        LINE + "  RUN the review of each [Review]\n\n"
        "  SCENARIO OUTLINE: Review\n"
        "    GIVEN the diff of the pull request {pr.number} of octo/hello\n"
        "      AS [diff]\n\n"
        "    PER [pr] IN {merged.items}\n"
    )
    github = project.github()
    run = project.run(body, github, inputs={"time": "2026-01-01"})
    assert run.status == "passed", run.explain()
    asked = [given["pull_number"] for name, given in github.calls if name == "pulls_list_files"]
    assert asked == [1346]
