"""What the steps that open an issue or a pull request share."""

from __future__ import annotations

from typing import Any

from skein import Result

from skein_steps_github.values import REPO, REPO_RULE, names

OUTPUTS: dict[str, Any] = {"id": int, "number": int, "url": str}
DRY_OUTPUTS = {"id": 0, "number": 0, "url": "dry-run"}
REQUEST_ONCE = "{repo} {branch} {title}"  # the natural key
REQUEST_RULES = {"branch": "required", "repo": REPO_RULE, "title": "required"}
REQUEST_PARAMS = {
    "branch": "The branch with the changes. From a fork: `owner:branch`.",
    "repo": REPO,
    "title": "The title of the pull request, one line.",
}


def opened(answer: dict[str, Any]) -> Result:
    outputs = {"id": answer["id"], "number": answer["number"], "url": answer.get("html_url") or ""}
    return Result(0, outputs=outputs)


def request_opened(ctx: Any, repo: str, branch: str, target: str, title: str, text: str) -> Result:
    """Open one pull request. `text` is the description, and may be empty."""
    body = {"head": branch, "base": target, "title": title}
    if text.strip():
        body["body"] = text
    return opened(ctx.drivers.github.pulls_create(*names(repo), body))
