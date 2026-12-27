"""`GIVEN the pull request {id} of {repo}`: read one pull request."""

from __future__ import annotations

from typing import Any

from skein import File, Result, given

from skein_steps_github.values import (
    NUMBER,
    NUMBER_RULE,
    PR_FIELDS,
    REPO,
    REPO_RULE,
    names,
    pull_request,
    written,
)


@given(
    "the pull request {id} of {repo}",
    params={"id": NUMBER, "repo": REPO},
    examples=["GIVEN the pull request 12 of octo/hello"],
    drivers={"github": ["pulls_get"]},
    rules={"id": NUMBER_RULE, "repo": REPO_RULE},
    outputs={**PR_FIELDS, "file": File},
)
def read_pull_request(ctx: Any, id: int, repo: str) -> Result:
    """Read a pull request of GitHub: its common fields as plain values, and everything that GitHub
    gives as a file."""
    answer = ctx.drivers.github.pulls_get(*names(repo), id)
    file = written(ctx, "pull_request.json", [answer])
    return Result(0, outputs={**pull_request(answer), "file": file})
