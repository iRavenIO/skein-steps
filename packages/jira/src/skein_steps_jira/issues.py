"""What the steps that read share: the common fields of an issue, and a file of JSON lines."""

from __future__ import annotations

import json
from collections.abc import Sequence
from typing import Any

from skein import File

from skein_steps_jira.documents import to_text

KEY = "The key of the issue, such as `EX-1`."
FIELDS = ["summary", "description", "status", "issuetype", "labels", "assignee"]


def common(issue: dict[str, Any]) -> dict[str, Any]:
    """The fields that most flows need, each as one plain value. A missing one is empty."""
    fields = issue.get("fields") or {}
    return {
        "key": issue["key"],
        "summary": fields.get("summary") or "",
        "description": to_text(fields.get("description")),
        "status": _of(fields, "status", "name"),
        "type": _of(fields, "issuetype", "name"),
        "labels": fields.get("labels") or [],
        "assignee": _of(fields, "assignee", "displayName"),
    }


def _of(fields: dict[str, Any], field: str, name: str) -> str:
    return (fields.get(field) or {}).get(name) or ""


def written(ctx: Any, name: str, rows: Sequence[dict[str, Any]]) -> File:
    """A file in the work directory with one line of JSON for each row."""
    target = ctx.workdir / name
    with target.open("wb") as file:
        for row in rows:
            line = json.dumps(row, ensure_ascii=False)
            file.write(line.encode("utf-8", "backslashreplace") + b"\n")
    return File(target)
