"""`THEN the issue {summary} is opened in {project}`: open a task."""

from __future__ import annotations

from typing import Any

from skein import Result, then

from skein_steps_jira.opening import DRIVERS, DRY_OUTPUTS, ONCE, OUTPUTS, PARAMS, RULES, opened


@then(
    "the issue {summary} is opened in {project}",
    params=PARAMS,
    examples=["THEN the issue The report is empty is opened in EX"],
    drivers=DRIVERS,
    once=ONCE,
    rules=RULES,
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def open_issue(ctx: Any, summary: str, project: str, text: str = "") -> Result:
    """Open an issue of the type Task in a project of Jira. The doc string is its description, as
    plain text."""
    return opened(ctx, summary, project, "Task", text)
