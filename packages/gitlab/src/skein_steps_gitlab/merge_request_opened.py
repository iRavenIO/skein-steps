"""`START when a merge request is opened in {project}`: a pipeline for a merge request."""

from __future__ import annotations

from typing import Any

from skein import Result, start


@start(
    "when a merge request is opened in {project}",
    params={"project": "The path of the project, such as `my-group/my-project`. Not its number."},
    examples=["START when a merge request is opened in my-group/my-project"],
    rules={"project": "required"},
    outputs={"iid": int},
)
def merge_request_opened(
    ctx: Any,
    project: str,
    event: str = "",
    merge_request_project: str = "",
    merge_request_iid: str = "",
) -> Result:
    """Match a pipeline of GitLab CI for a merge request of the project. GitLab starts one when the
    merge request is opened and again after each push to it, and does not say which it is."""
    if event != "merge_request_event":
        return Result.skip(f"the pipeline runs for {event or 'no event'}, not for a merge request")
    if merge_request_project.casefold() != project.casefold():
        return Result.skip(f"the merge request is in {merge_request_project}, not in {project}")
    return Result(0, outputs={"iid": int(merge_request_iid)})
