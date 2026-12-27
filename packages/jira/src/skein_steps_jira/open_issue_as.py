"""`THEN the issue {summary} is opened in {project} as {type}`: open an issue of any type."""

from __future__ import annotations

from typing import Any

from skein import Result, then

from skein_steps_jira.opening import DRIVERS, DRY_OUTPUTS, ONCE, OUTPUTS, PARAMS, RULES, opened


@then(
    "the issue {summary} is opened in {project} as {type}",
    params={**PARAMS, "type": "A type of issue that the project has, such as `Bug`."},
    examples=["THEN the issue The report is empty is opened in EX as Bug"],
    drivers=DRIVERS,
    once=ONCE,
    rules={**RULES, "type": "required"},
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def open_issue_as(ctx: Any, summary: str, project: str, type: str, text: str = "") -> Result:
    """Open an issue of a type that the line names in a project of Jira. The doc string is its
    description, as plain text."""
    return opened(ctx, summary, project, type, text)
