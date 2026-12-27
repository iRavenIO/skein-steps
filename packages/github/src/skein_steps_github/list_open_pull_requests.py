"""`GIVEN the open pull requests of {repo}`: list them."""

from __future__ import annotations

from typing import Any

from skein import File, Result, given

from skein_steps_github.values import REPO, REPO_RULE, names, pull_request, written


@given(
    "the open pull requests of {repo}",
    params={"repo": REPO},
    examples=["GIVEN the open pull requests of octo/hello"],
    drivers={"github": ["pulls_list"]},
    rules={"repo": REPO_RULE},
    outputs={"file": File, "count": int},
)
def list_open_pull_requests(ctx: Any, repo: str) -> Result:
    """List the open pull requests of a repository of GitHub, as a file of JSON lines with the
    common fields of each."""
    found = ctx.drivers.github.pulls_list(*names(repo), state="open")
    rows = [pull_request(answer) for answer in found]
    file = written(ctx, "pull_requests.jsonl", rows)
    return Result(0, outputs={"file": file, "count": len(rows)})
