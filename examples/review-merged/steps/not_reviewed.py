"""Says in the comment that the model refused to review a change.

It is a step of this project, because which failures end a review, and which come again in the next
round, belongs here."""

from typing import Any

from skein import Result, otherwise

REFUSED = "refusal"  # the reason of a model that does not answer because of what the text says


@otherwise(
    "the comment says that the model refused",
    examples=["OTHERWISE the comment says that the model refused"],
    outputs={"text": str},
)
def not_reviewed(ctx: Any) -> Result:
    """Give a comment for a change that the model refused. After any other failure the review stays
    failed, so the next round tries it again."""
    if ctx.failure.reason != REFUSED:
        return Result.fail("only a refusal ends a review; the next round tries this one again")
    return Result(
        0,
        outputs={"text": "The model refused to review this change. Please look at it yourself."},
    )
