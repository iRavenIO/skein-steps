"""What the steps share: the parameters, the common fields of an answer, and files of JSON lines."""

from __future__ import annotations

import json
import re
from collections.abc import Sequence
from typing import Any

from skein import File

PROJECT = "The path of the project, such as `my-group/my-project`, or its number."
NUMBER = "The number of the merge request in its project, the 12 of `!12`."
NUMBER_RULE = "required|int|min:1|convert"
MR_FIELDS: dict[str, Any] = {
    "id": int,
    "iid": int,
    "title": str,
    "description": str,
    "state": str,
    "draft": bool,
    "author": str,
    "source_branch": str,
    "target_branch": str,
    "labels": list[str],
    "sha": str,
    "merged_at": str,
    "url": str,
}
COMMAND = re.compile(r"(^|[\r\n])([ \t]*)/(?=\w)")


def merge_request(answer: dict[str, Any]) -> dict[str, Any]:
    """The fields that most flows need, each as one plain value. A missing one is empty."""
    return {
        **issue(answer),
        "draft": bool(answer.get("draft")),
        "source_branch": answer.get("source_branch") or "",
        "target_branch": answer.get("target_branch") or "",
        "sha": answer.get("sha") or "",
        "merged_at": answer.get("merged_at") or "",
    }


def issue(answer: dict[str, Any]) -> dict[str, Any]:
    """The common fields of an issue, which a merge request has too."""
    return {
        "id": answer["id"],
        "iid": answer["iid"],
        "title": answer.get("title") or "",
        "description": answer.get("description") or "",
        "state": answer.get("state") or "",
        "author": (answer.get("author") or {}).get("username") or "",
        "labels": answer.get("labels") or [],
        "url": answer.get("web_url") or "",
    }


def without_commands(text: str) -> str:
    """The text with a backslash before the `/` that starts a line. GitLab carries out a line such
    as `/merge`, and shows `\\/merge` as `/merge`."""
    return COMMAND.sub(r"\1\2\\/", text)


def written(ctx: Any, name: str, rows: Sequence[dict[str, Any]]) -> File:
    """A file in the work directory with one line of JSON for each row."""
    target = ctx.workdir / name
    with target.open("wb") as file:
        for row in rows:
            line = json.dumps(row, ensure_ascii=False)
            file.write(line.encode("utf-8", "backslashreplace") + b"\n")
    return File(target)
