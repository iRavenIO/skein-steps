"""`THEN a merge request from {branch} into {target} is opened in {project} with title {title}`."""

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
    "a merge request from {branch} into {target} is opened in {project} with title {title}",
    params={**REQUEST_PARAMS, "target": "The branch that gets the changes."},
    examples=[
        "THEN a merge request from fix-1 into release is opened in my-group/my-project"
        " with title Fix the report"
    ],
    drivers={"gitlab": ["post_projects_merge_requests"]},
    once=REQUEST_ONCE,
    rules={**REQUEST_RULES, "target": "required"},
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def open_merge_request_into(
    ctx: Any, branch: str, target: str, project: str, title: str, text: str = ""
) -> Result:
    """Open a merge request of GitLab into a branch that the line names. The doc string is its
    description, in Markdown."""
    return request_opened(ctx, project, branch, target, title, text)
