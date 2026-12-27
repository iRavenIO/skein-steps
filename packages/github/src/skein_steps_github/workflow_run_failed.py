"""`START when a workflow run fails in {repo}`: a workflow that follows another one."""

from __future__ import annotations

from typing import Any

from skein import Result, start

from skein_steps_github.events import NotMeant, payload
from skein_steps_github.values import REPO, REPO_RULE

FAILED = ("failure", "timed_out", "startup_failure")


@start(
    "when a workflow run fails in {repo}",
    params={"repo": REPO},
    examples=["START when a workflow run fails in octo/hello"],
    rules={"repo": REPO_RULE},
    outputs={"id": int, "name": str, "url": str},
)
def workflow_run_failed(ctx: Any, repo: str, event: str = "", event_path: str = "") -> Result:
    """Match a workflow of GitHub Actions that runs because a run of another workflow of the
    repository failed."""
    try:
        found = payload(event, event_path, ("workflow_run",), repo)
    except NotMeant as other:
        return Result.skip(str(other))
    except (OSError, ValueError) as error:
        return Result.fail(f"cannot read the event in {event_path!r}: {error}")
    run = found["workflow_run"]
    if found.get("action") != "completed" or run.get("conclusion") not in FAILED:
        return Result.skip(f"the run of {run.get('name')!r} did not fail: {run.get('conclusion')}")
    return Result(0, outputs={"id": run["id"], "name": run["name"], "url": run["html_url"]})
