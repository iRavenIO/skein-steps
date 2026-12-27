"""What the two steps that open an issue share."""

from __future__ import annotations

from typing import Any

from skein import Result

from skein_steps_jira.documents import to_document

ONCE = "{project} {summary}"  # the natural key: one issue with this title in this project
DRIVERS = {"jira": ["create_issue"]}
RULES = {"summary": "required", "project": "required"}
OUTPUTS: dict[str, Any] = {"key": str, "id": str}
DRY_OUTPUTS = {"key": "dry-run", "id": "dry-run"}
PARAMS = {
    "summary": "The title of the issue, one line.",
    "project": "The key of the project, such as `EX`.",
}


def opened(ctx: Any, summary: str, project: str, kind: str, text: str) -> Result:
    """Open one issue. `text` is the description, and may be empty."""
    fields: dict[str, Any] = {
        "project": {"key": project},
        "summary": summary,
        "issuetype": {"name": kind},
    }
    if text.strip():
        fields["description"] = to_document(text)
    answer = ctx.drivers.jira.create_issue({"fields": fields})
    return Result(0, outputs={"key": answer["key"], "id": answer["id"]})
