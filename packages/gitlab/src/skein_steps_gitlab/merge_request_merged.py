"""`START when a merge request is merged in {project}`: a pipeline for the merge commit."""

from __future__ import annotations

import re
from typing import Any

from skein import Result, start

# The usual message of GitLab for a merge commit: its first line and its last one.
INTO = re.compile(r"Merge branch '.+' into '(.+)'")
REFERENCE = re.compile(r"See merge request (\S+)!([0-9]+)")


@start(
    "when a merge request is merged in {project}",
    params={"project": "The path of the project, such as `my-group/my-project`. Not its number."},
    examples=["START when a merge request is merged in my-group/my-project"],
    rules={"project": "required"},
    outputs={"iid": int},
)
def merge_request_merged(
    ctx: Any,
    project: str,
    event: str = "",
    event_project: str = "",
    commit_branch: str = "",
    commit_message: str = "",
) -> Result:
    """Match a pipeline of GitLab CI for the merge commit of a merge request of the project. The
    commit must have the message that GitLab writes by itself."""
    if event != "push" or event_project.casefold() != project.casefold():
        return Result.skip(f"the pipeline runs for {event or 'no event'} in {event_project!r}")
    lines = commit_message.strip().splitlines() or [""]
    into, reference = INTO.fullmatch(lines[0].strip()), REFERENCE.fullmatch(lines[-1].strip())
    # A new branch that starts at the merge has the same commit, and is no merge.
    if not into or not reference or into[1] != commit_branch:
        return Result.skip(f"the commit on {commit_branch!r} is not the merge of a merge request")
    if reference[1].casefold() != project.casefold():
        return Result.skip(f"the merge request is in {reference[1]}, not in {project}")
    return Result(0, outputs={"iid": int(reference[2])})
