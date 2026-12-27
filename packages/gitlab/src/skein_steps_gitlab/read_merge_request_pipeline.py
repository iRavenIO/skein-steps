"""`GIVEN the pipeline of the merge request {id} of {project}`: read how its newest pipeline is."""

from __future__ import annotations

from typing import Any

from skein import Result, given

from skein_steps_gitlab.values import NUMBER, NUMBER_RULE, PROJECT


@given(
    "the pipeline of the merge request {id} of {project}",
    params={"id": NUMBER, "project": PROJECT},
    examples=["GIVEN the pipeline of the merge request 12 of my-group/my-project"],
    drivers={"gitlab": ["get_projects_merge_requests_pipelines"]},
    rules={"id": NUMBER_RULE, "project": "required"},
    outputs={"id": int, "status": str, "passed": bool, "url": str},
)
def read_merge_request_pipeline(ctx: Any, id: int, project: str) -> Result:
    """Read the newest pipeline of a merge request of GitLab. Without one the status is `none`, and
    `passed` is false."""
    found = ctx.drivers.gitlab.get_projects_merge_requests_pipelines(project, id)
    newest: dict[str, Any] = max(found, key=lambda pipeline: int(pipeline["id"]), default={})
    status = newest.get("status") or "none"
    outputs = {
        "id": newest.get("id") or 0,
        "status": status,
        "passed": status == "success",
        "url": newest.get("web_url") or "",
    }
    return Result(0, outputs=outputs)
