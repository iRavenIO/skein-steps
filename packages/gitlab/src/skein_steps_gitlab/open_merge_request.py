"""`THEN a merge request from {branch} is opened in {project} with title {title}`."""

from __future__ import annotations

from typing import Any

from skein import Result, then

from skein_steps_gitlab.opening import (
    DRY_OUTPUTS,
    OUTPUTS,
    REQUEST_ONCE,
    REQUEST_PARAMS,
    REQUEST_RULES,
    request_opened,
)


@then(
    "a merge request from {branch} is opened in {project} with title {title}",
    params=REQUEST_PARAMS,
    examples=[
        "THEN a merge request from fix-1 is opened in my-group/my-project with title Fix the report"
    ],
    drivers={"gitlab": ["get_projects_by_id", "post_projects_merge_requests"]},
    once=REQUEST_ONCE,
    rules=REQUEST_RULES,
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def open_merge_request(ctx: Any, branch: str, project: str, title: str, text: str = "") -> Result:
    """Open a merge request of GitLab into the default branch of the project. The doc string is its
    description, in Markdown."""
    target = ctx.drivers.gitlab.get_projects_by_id(project).get("default_branch")
    if not target:
        return Result.fail(f"{project} has no default branch: name the target with `into`")
    return request_opened(ctx, project, branch, target, title, text)
