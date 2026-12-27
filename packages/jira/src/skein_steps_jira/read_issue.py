"""`GIVEN the issue {key}`: read one issue."""

from __future__ import annotations

from typing import Any

from skein import File, Result, given

from skein_steps_jira.issues import KEY, common, written


@given(
    "the issue {key}",
    params={"key": KEY},
    examples=["GIVEN the issue EX-1"],
    drivers={"jira": ["get_issue"]},
    rules={"key": "required"},
    outputs={
        "key": str,
        "summary": str,
        "description": str,
        "status": str,
        "type": str,
        "labels": list[str],
        "assignee": str,
        "file": File,
    },
)
def read_issue(ctx: Any, key: str) -> Result:
    """Read an issue of Jira: its common fields as plain values, and everything that Jira gives as
    a file."""
    issue = ctx.drivers.jira.get_issue(key)
    return Result(0, outputs={**common(issue), "file": written(ctx, "issue.json", [issue])})
