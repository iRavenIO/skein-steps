"""`THEN the issue {title} is opened in {repo}`: open an issue."""

from __future__ import annotations

from typing import Any

from skein import Result, then

from skein_steps_github.opening import DRY_OUTPUTS, OUTPUTS, opened
from skein_steps_github.values import REPO, REPO_RULE, names


@then(
    "the issue {title} is opened in {repo}",
    params={"title": "The title of the issue, one line.", "repo": REPO},
    examples=["THEN the issue The report is empty is opened in octo/hello"],
    drivers={"github": ["issues_create"]},
    once="{repo} {title}",
    rules={"title": "required", "repo": REPO_RULE},
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def open_github_issue(ctx: Any, title: str, repo: str, text: str = "") -> Result:
    """Open an issue in a repository of GitHub. The doc string is its description, in Markdown."""
    body = {"title": title}
    if text.strip():
        body["body"] = text
    return opened(ctx.drivers.github.issues_create(*names(repo), body))
