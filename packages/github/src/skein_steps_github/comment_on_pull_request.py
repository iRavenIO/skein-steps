"""`THEN {text} is posted as a comment on the pull request {id} of {repo}`."""

from __future__ import annotations

from typing import Any

from skein import Result, then

from skein_steps_github.values import NUMBER, NUMBER_RULE, REPO, REPO_RULE, names


@then(
    "{text} is posted as a comment on the pull request {id} of {repo}",
    params={"text": "The comment, in Markdown.", "id": NUMBER, "repo": REPO},
    examples=["THEN Thank you. is posted as a comment on the pull request 12 of octo/hello"],
    drivers={"github": ["issues_create_comment"]},
    rules={"id": NUMBER_RULE, "repo": REPO_RULE},
    outputs={"id": int},
    dry_outputs={"id": 0},
)
def comment_on_pull_request(ctx: Any, text: str, id: int, repo: str) -> Result:
    """Post a comment on a pull request of GitHub. It is never repeated, because that would post it
    twice."""
    if not text.strip():
        return Result.fail("the comment has no text")
    answer = ctx.drivers.github.issues_create_comment(*names(repo), id, {"body": text})
    return Result(0, outputs={"id": answer["id"]})
