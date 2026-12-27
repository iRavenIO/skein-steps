"""`GIVEN the issues of {repo} matching {query}`: find issues."""

from __future__ import annotations

from typing import Any

from skein import File, Result, given

from skein_steps_github.values import REPO, REPO_RULE, issue, written


@given(
    "the issues of {repo} matching {query}",
    params={"repo": REPO, "query": "Words, and the terms of GitHub's search such as `is:open`."},
    examples=["GIVEN the issues of octo/hello matching empty report is:open"],
    drivers={"github": ["search_issues_and_pull_requests"]},
    rules={"repo": REPO_RULE, "query": "required"},
    outputs={"file": File, "count": int, "complete": bool},
)
def search_github_issues(ctx: Any, repo: str, query: str) -> Result:
    """Find the issues of a repository of GitHub, as a file of JSON lines with the common fields of
    each. `complete` is false when GitHub did not give all of them."""
    asked = f"repo:{repo} is:issue {query}"
    answer = ctx.drivers.github.search_issues_and_pull_requests(asked)
    rows = [issue(found) for found in answer["items"]]
    outputs = {
        "file": written(ctx, "issues.jsonl", rows),
        "count": len(rows),
        "complete": not answer["incomplete_results"] and answer["total_count"] <= len(rows),
    }
    return Result(0, outputs=outputs)
