"""`THEN the issue {key} is moved to {status}`: change the status of an issue."""

from __future__ import annotations

from typing import Any

from skein import Result, then

from skein_steps_jira.issues import KEY, common


@then(
    "the issue {key} is moved to {status}",
    params={"key": KEY, "status": "The name of a status, in capitals or not, such as `Done`."},
    examples=["THEN the issue EX-1 is moved to Done"],
    drivers={"jira": ["get_issue", "get_transitions", "do_transition"]},
    rules={"key": "required", "status": "required"},
    outputs={"status": str, "moved": bool},
    dry_outputs={"status": "dry-run", "moved": False},
)
def move_issue(ctx: Any, key: str, status: str) -> Result:
    """Move an issue of Jira to a status, in one transition. An issue that has the status already
    stays as it is, and `moved` is false."""
    jira = ctx.drivers.jira
    now: str = common(jira.get_issue(key, fields=["status"]))["status"]
    if now.casefold() == status.casefold():
        return Result(0, outputs={"status": now, "moved": False})
    ways = {way["to"]["name"]: way["id"] for way in jira.get_transitions(key)["transitions"]}
    for name, transition in ways.items():
        if name.casefold() == status.casefold():
            jira.do_transition(key, {"transition": {"id": transition}})
            return Result(0, outputs={"status": name, "moved": True})
    known = ", ".join(ways) or "no other status"
    return Result.fail(f"{key} cannot move from {now} to {status}, only to: {known}")
