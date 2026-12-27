"""`GIVEN the merge requests of {project} merged since {time}`: list what is new."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from skein import File, Result, given

from skein_steps_gitlab.values import PROJECT, merge_request, written


@given(
    "the merge requests of {project} merged since {time}",
    params={
        "project": PROJECT,
        "time": "A date or a time as in ISO 8601, in UTC when it names no zone.",
    },
    examples=["GIVEN the merge requests of my-group/my-project merged since 2026-12-01"],
    drivers={"gitlab": ["get_projects_merge_requests"]},
    rules={"project": "required"},
    outputs={"file": File, "items": list, "count": int},
)
def list_merged_merge_requests(ctx: Any, project: str, time: str) -> Result:
    """List the merge requests of a project of GitLab that were merged at a time or later, the
    oldest first: as a file of JSON lines, and as a list without the descriptions."""
    try:
        since = _moment(time.strip())
    except ValueError:
        return Result.fail(f"{time!r} is no time: write it as 2026-12-01 or 2026-12-01T09:30:00Z")
    found = ctx.drivers.gitlab.get_projects_merge_requests(
        project, state="merged", merged_after=since.isoformat()
    )
    # An older GitLab does not know `merged_after` and gives all of them.
    dated = [(_moment(answer["merged_at"]), answer) for answer in found if answer.get("merged_at")]
    dated.sort(key=lambda pair: pair[0])
    rows = [merge_request(answer) for merged_at, answer in dated if merged_at >= since]
    items = [{name: row[name] for name in row if name != "description"} for row in rows]
    file = written(ctx, "merge_requests.jsonl", rows)
    return Result(0, outputs={"file": file, "items": items, "count": len(rows)})


def _moment(time: str) -> datetime:
    at = datetime.fromisoformat(time)
    return at.astimezone(UTC) if at.tzinfo else at.replace(tzinfo=UTC)
