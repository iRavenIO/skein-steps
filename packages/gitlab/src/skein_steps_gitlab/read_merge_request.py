"""`GIVEN the merge request {id} of {project}`: read one merge request."""

from __future__ import annotations

from typing import Any

from skein import File, Result, given

from skein_steps_gitlab.values import (
    MR_FIELDS,
    NUMBER,
    NUMBER_RULE,
    PROJECT,
    merge_request,
    written,
)


@given(
    "the merge request {id} of {project}",
    params={"id": NUMBER, "project": PROJECT},
    examples=["GIVEN the merge request 12 of my-group/my-project"],
    drivers={"gitlab": ["get_projects_merge_requests_by_merge_request_iid"]},
    rules={"id": NUMBER_RULE, "project": "required"},
    outputs={**MR_FIELDS, "file": File},
)
def read_merge_request(ctx: Any, id: int, project: str) -> Result:
    """Read a merge request of GitLab: its common fields as plain values, and everything that
    GitLab gives as a file."""
    answer = ctx.drivers.gitlab.get_projects_merge_requests_by_merge_request_iid(project, id)
    file = written(ctx, "merge_request.json", [answer])
    return Result(0, outputs={**merge_request(answer), "file": file})
