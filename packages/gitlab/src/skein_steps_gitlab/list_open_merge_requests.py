"""`GIVEN the open merge requests of {project}`: list them."""

from __future__ import annotations

from typing import Any

from skein import File, Result, given

from skein_steps_gitlab.values import PROJECT, merge_request, written


@given(
    "the open merge requests of {project}",
    params={"project": PROJECT},
    examples=["GIVEN the open merge requests of my-group/my-project"],
    drivers={"gitlab": ["get_projects_merge_requests"]},
    rules={"project": "required"},
    outputs={"file": File, "count": int},
)
def list_open_merge_requests(ctx: Any, project: str) -> Result:
    """List the open merge requests of a project of GitLab, as a file of JSON lines with the common
    fields of each."""
    found = ctx.drivers.gitlab.get_projects_merge_requests(project, state="opened")
    rows = [merge_request(answer) for answer in found]
    file = written(ctx, "merge_requests.jsonl", rows)
    return Result(0, outputs={"file": file, "count": len(rows)})
