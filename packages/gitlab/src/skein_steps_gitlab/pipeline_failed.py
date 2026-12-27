"""`START when a pipeline fails in {project}`: a job that runs because another one failed."""

from __future__ import annotations

from typing import Any

from skein import Result, start


@start(
    "when a pipeline fails in {project}",
    params={"project": "The path of the project, such as `my-group/my-project`. Not its number."},
    examples=["START when a pipeline fails in my-group/my-project"],
    rules={"project": "required"},
    outputs={"id": int, "url": str},
)
def pipeline_failed(
    ctx: Any,
    project: str,
    event_project: str = "",
    pipeline_id: str = "",
    pipeline_url: str = "",
    pipeline_status: str = "",
) -> Result:
    """Match a failed pipeline of the project. GitLab CI has no variable for that, so the job sets
    `pipeline_status` to `failed` itself and runs with `when: on_failure`."""
    if pipeline_status != "failed":
        return Result.skip(f"the pipeline is {pipeline_status or 'not said to have failed'}")
    if event_project.casefold() != project.casefold():
        return Result.skip(f"the pipeline is in {event_project!r}, not in {project}")
    return Result(0, outputs={"id": int(pipeline_id), "url": pipeline_url})
