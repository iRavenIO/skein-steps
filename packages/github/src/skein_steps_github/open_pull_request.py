"""`THEN a pull request from {branch} is opened in {repo} with title {title}`."""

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
from skein_steps_github.values import names


@then(
    "a pull request from {branch} is opened in {repo} with title {title}",
    params=REQUEST_PARAMS,
    examples=["THEN a pull request from fix-1 is opened in octo/hello with title Fix the report"],
    drivers={"github": ["repos_get", "pulls_create"]},
    once=REQUEST_ONCE,
    rules=REQUEST_RULES,
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def open_pull_request(ctx: Any, branch: str, repo: str, title: str, text: str = "") -> Result:
    """Open a pull request of GitHub into the default branch of the repository. The doc string is
    its description, in Markdown."""
    target = ctx.drivers.github.repos_get(*names(repo)).get("default_branch")
    if not target:
        return Result.fail(f"{repo} has no default branch: name the target with `into`")
    return request_opened(ctx, repo, branch, target, title, text)
