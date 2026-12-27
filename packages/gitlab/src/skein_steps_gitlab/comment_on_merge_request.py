"""`THEN {text} is posted as a comment on the merge request {id} of {project}`."""

from __future__ import annotations

from typing import Any

from skein import Result, then

from skein_steps_gitlab.values import NUMBER, NUMBER_RULE, PROJECT, without_commands


@then(
    "{text} is posted as a comment on the merge request {id} of {project}",
    params={"text": "The comment, in Markdown.", "id": NUMBER, "project": PROJECT},
    examples=[
        "THEN Thank you. is posted as a comment on the merge request 12 of my-group/my-project"
    ],
    drivers={"gitlab": ["post_projects_merge_requests_notes"]},
    rules={"id": NUMBER_RULE, "project": "required"},
    outputs={"id": int},
    dry_outputs={"id": 0},
)
def comment_on_merge_request(ctx: Any, text: str, id: int, project: str) -> Result:
    """Post a comment on a merge request of GitLab. It is never repeated, because that would post
    it twice."""
    if not text.strip():
        return Result.fail("the comment has no text")
    body = {"body": without_commands(text)}
    answer = ctx.drivers.gitlab.post_projects_merge_requests_notes(project, id, body)
    return Result(0, outputs={"id": answer["id"]})
