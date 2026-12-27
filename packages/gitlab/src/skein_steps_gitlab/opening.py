"""What the steps that open an issue or a merge request share."""

from __future__ import annotations

from typing import Any

from skein import Result

from skein_steps_gitlab.values import PROJECT, without_commands

OUTPUTS: dict[str, Any] = {"id": int, "iid": int, "url": str}
DRY_OUTPUTS = {"id": 0, "iid": 0, "url": "dry-run"}
REQUEST_ONCE = "{project} {branch} {title}"  # the natural key
REQUEST_RULES = {"branch": "required", "project": "required", "title": "required"}
REQUEST_PARAMS = {
    "branch": "The branch with the changes.",
    "project": PROJECT,
    "title": "The title of the merge request, one line.",
}


def opened(answer: dict[str, Any]) -> Result:
    names = {"id": answer["id"], "iid": answer["iid"], "url": answer.get("web_url") or ""}
    return Result(0, outputs=names)


def request_opened(
    ctx: Any, project: str, branch: str, target: str, title: str, text: str
) -> Result:
    """Open one merge request. `text` is the description, and may be empty."""
    body = {"source_branch": branch, "target_branch": target, "title": title}
    if text.strip():
        body["description"] = without_commands(text)
    return opened(ctx.drivers.gitlab.post_projects_merge_requests(project, body))
