"""`THEN {text} is posted as a reply to {message:json}`: answer in the thread of a message."""

from __future__ import annotations

from typing import Any

from skein import Result, then

from skein_steps_slack.posting import DRY_OUTPUTS, OUTPUTS, TEXT, post


@then(
    "{text} is posted as a reply to {message:json}",
    params={
        "text": TEXT,
        "message": "The output `message` of a line that posted, or a row of `read_messages`.",
    },
    examples=["THEN It is solved. is posted as a reply to {posted.message}"],
    drivers={"slack": ["chat_post_message"]},
    rules={"text": "required"},
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def reply_to_message(ctx: Any, text: str, message: Any) -> Result:
    """Post a reply in the thread of a message. A reply to a reply goes to the same thread. It is
    never repeated, because that would post it twice."""
    known = message if isinstance(message, dict) else {}
    channel, ts = known.get("channel"), known.get("ts")
    if not (isinstance(channel, str) and channel and isinstance(ts, str) and ts):
        return Result.fail("a message to reply to has the texts `channel` and `ts`")
    return post(ctx, text, channel, thread=known.get("thread_ts") or ts)
