"""`THEN a pull request from {branch} into {target} is opened in {repo} with title {title}`."""

from __future__ import annotations

from typing import Any

from skein import Result, then

from skein_steps_github.opening import (
    DRY_OUTPUTS,
    OUTPUTS,
    REQUEST_ONCE,
    REQUEST_PARAMS,
    REQUEST_RULES,
    request_opened,
)


@then(
    "a pull request from {branch} into {target} is opened in {repo} with title {title}",
    params={**REQUEST_PARAMS, "target": "The branch that gets the changes."},
    examples=[
        "THEN a pull request from fix-1 into release is opened in octo/hello"
        " with title Fix the report"
    ],
    drivers={"github": ["pulls_create"]},
    once=REQUEST_ONCE,
    rules={**REQUEST_RULES, "target": "required"},
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def open_pull_request_into(
    ctx: Any, branch: str, target: str, repo: str, title: str, text: str = ""
) -> Result:
    """Open a pull request of GitHub into a branch that the line names. The doc string is its
    description, in Markdown."""
    return request_opened(ctx, repo, branch, target, title, text)
