"""`GIVEN the comments of the issue {key}`: read what was said about an issue."""

from __future__ import annotations

from typing import Any

from skein import File, Result, given

from skein_steps_jira.documents import to_text
from skein_steps_jira.issues import KEY, written


@given(
    "the comments of the issue {key}",
    params={"key": KEY},
    examples=["GIVEN the comments of the issue EX-1"],
    drivers={"jira": ["get_comments"]},
    rules={"key": "required"},
    outputs={"file": File, "count": int},
)
def read_comments(ctx: Any, key: str) -> Result:
    """Read the comments of an issue of Jira, as a file of JSON lines, the oldest first."""
    answer = ctx.drivers.jira.get_comments(key, order_by="created")
    rows = [
        {
            "id": comment["id"],
            "author": (comment.get("author") or {}).get("displayName") or "",
            "text": to_text(comment.get("body")),
            "created": comment.get("created") or "",
        }
        for comment in answer["comments"]
    ]
    return Result(0, outputs={"file": written(ctx, "comments.jsonl", rows), "count": len(rows)})
