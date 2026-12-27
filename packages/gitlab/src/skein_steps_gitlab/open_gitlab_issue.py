"""`THEN the issue {title} is opened in {project}`: open an issue."""

from __future__ import annotations

from typing import Any

from skein import Result, then

from skein_steps_gitlab.opening import DRY_OUTPUTS, OUTPUTS, opened
from skein_steps_gitlab.values import PROJECT, without_commands


@then(
    "the issue {title} is opened in {project}",
    params={"title": "The title of the issue, one line.", "project": PROJECT},
    examples=["THEN the issue The report is empty is opened in my-group/my-project"],
    drivers={"gitlab": ["post_projects_issues"]},
    once="{project} {title}",
    rules={"title": "required", "project": "required"},
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def open_gitlab_issue(ctx: Any, title: str, project: str, text: str = "") -> Result:
    """Open an issue in a project of GitLab. The doc string is its description, in Markdown."""
    body = {"title": title}
    if text.strip():
        body["description"] = without_commands(text)
    return opened(ctx.drivers.gitlab.post_projects_issues(project, body))
