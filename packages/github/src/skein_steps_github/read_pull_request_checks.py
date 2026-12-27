"""`GIVEN the checks of the pull request {id} of {repo}`: read how its checks are."""

from __future__ import annotations

from typing import Any

from skein import File, Result, given

from skein_steps_github.values import NUMBER, NUMBER_RULE, REPO, REPO_RULE, names, written

GOOD = ("success", "neutral", "skipped")  # what lets a pull request through


@given(
    "the checks of the pull request {id} of {repo}",
    params={"id": NUMBER, "repo": REPO},
    examples=["GIVEN the checks of the pull request 12 of octo/hello"],
    drivers={"github": ["pulls_get", "checks_list_for_ref"]},
    rules={"id": NUMBER_RULE, "repo": REPO_RULE},
    outputs={"status": str, "passed": bool, "failed": list[str], "file": File, "count": int},
)
def read_pull_request_checks(ctx: Any, id: int, repo: str) -> Result:
    """Read the checks of the last commit of a pull request of GitHub. `status` is `failure`,
    `pending`, `success`, or `none` without checks; `passed` is true only for `success`."""
    github = ctx.drivers.github
    commit = github.pulls_get(*names(repo), id)["head"]["sha"]
    rows = [
        {
            "id": check["id"],
            "name": check["name"],
            "status": check["status"],
            "conclusion": check.get("conclusion") or "",
            "url": check.get("html_url") or "",
        }
        for check in github.checks_list_for_ref(*names(repo), commit)["check_runs"]
    ]
    done = [row for row in rows if row["status"] == "completed"]
    failed = [row["name"] for row in done if row["conclusion"] not in GOOD]
    if failed:
        status = "failure"
    elif len(done) < len(rows):
        status = "pending"
    else:
        status = "success" if rows else "none"
    outputs = {
        "status": status,
        "passed": status == "success",
        "failed": failed,
        "file": written(ctx, "checks.jsonl", rows),
        "count": len(rows),
    }
    return Result(0, outputs=outputs)
