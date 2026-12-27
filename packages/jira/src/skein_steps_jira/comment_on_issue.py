"""`THEN {text} is posted as a comment on the issue {key}`: say something about an issue."""

from __future__ import annotations

from typing import Any

from skein import Result, then

from skein_steps_jira.documents import to_document
from skein_steps_jira.issues import KEY


@then(
    "{text} is posted as a comment on the issue {key}",
    params={"text": "The comment, as plain text.", "key": KEY},
    examples=["THEN Fixed in 1.2. is posted as a comment on the issue EX-1"],
    drivers={"jira": ["add_comment"]},
    rules={"key": "required"},
    outputs={"id": str},
    dry_outputs={"id": "dry-run"},
)
def comment_on_issue(ctx: Any, text: str, key: str) -> Result:
    """Post a comment on an issue of Jira. It is never repeated, because that would post it
    twice."""
    if not text.strip():
        return Result.fail("the comment has no text")
    answer = ctx.drivers.jira.add_comment(key, {"body": to_document(text)})
    return Result(0, outputs={"id": answer["id"]})
