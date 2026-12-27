"""`START when a pull request is opened in {repo}`: a workflow for a new pull request."""

from __future__ import annotations

from typing import Any

from skein import Result, start

from skein_steps_github.events import PULL_REQUEST, NotMeant, payload
from skein_steps_github.values import REPO, REPO_RULE


@start(
    "when a pull request is opened in {repo}",
    params={"repo": REPO},
    examples=["START when a pull request is opened in octo/hello"],
    rules={"repo": REPO_RULE},
    outputs={"number": int},
)
def pull_request_opened(ctx: Any, repo: str, event: str = "", event_path: str = "") -> Result:
    """Match a workflow of GitHub Actions that runs because a pull request of the repository was
    opened, and not because it was changed."""
    try:
        found = payload(event, event_path, PULL_REQUEST, repo)
    except NotMeant as other:
        return Result.skip(str(other))
    except (OSError, ValueError) as error:
        return Result.fail(f"cannot read the event in {event_path!r}: {error}")
    if found.get("action") != "opened":
        return Result.skip(f"the pull request was not opened: {found.get('action')}")
    return Result(0, outputs={"number": found["number"]})
