"""What the steps share: the parameters, the common fields of an answer, and files of JSON lines."""

from __future__ import annotations

import json
from collections.abc import Sequence
from typing import Any

from skein import File

REPO = "The repository, as `owner/name`."
REPO_RULE = r"required|regex:[^/\s]+/[^/\s]+"
NUMBER = "The number of the pull request, the 12 of `#12`."
NUMBER_RULE = "required|int|min:1|convert"
PR_FIELDS: dict[str, Any] = {
    "id": int,
    "number": int,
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


def names(repo: str) -> tuple[str, str]:
    """The owner and the name. `REPO_RULE` made sure that there are two."""
    owner, name = repo.split("/")
    return owner, name


def pull_request(answer: dict[str, Any]) -> dict[str, Any]:
    """The fields that most flows need, each as one plain value. A missing one is empty."""
    head, base = answer.get("head") or {}, answer.get("base") or {}
    common = issue(answer)
    if answer.get("merged_at"):  # GitHub calls it `closed`, like one that was given up
        common["state"] = "merged"
    return {
        **common,
        "draft": bool(answer.get("draft")),
        "source_branch": head.get("ref") or "",
        "target_branch": base.get("ref") or "",
        "sha": head.get("sha") or "",
        "merged_at": answer.get("merged_at") or "",
    }


def issue(answer: dict[str, Any]) -> dict[str, Any]:
    """The common fields of an issue, which a pull request has too."""
    return {
        "id": answer["id"],
        "number": answer["number"],
        "title": answer.get("title") or "",
        "description": answer.get("body") or "",
        "state": answer.get("state") or "",
        "author": (answer.get("user") or {}).get("login") or "",
        "labels": [label["name"] for label in answer.get("labels") or []],
        "url": answer.get("html_url") or "",
    }


def written(ctx: Any, name: str, rows: Sequence[dict[str, Any]]) -> File:
    """A file in the work directory with one line of JSON for each row."""
    target = ctx.workdir / name
    with target.open("wb") as file:
        for row in rows:
            line = json.dumps(row, ensure_ascii=False)
            file.write(line.encode("utf-8", "backslashreplace") + b"\n")
    return File(target)
