"""`THEN {text} is posted to the channel {channel}`: send a message."""

from __future__ import annotations

from typing import Any

from skein import Result, then

from skein_steps_slack.posting import CHANNEL, DRY_OUTPUTS, OUTPUTS, TEXT, post


@then(
    "{text} is posted to the channel {channel}",
    params={"text": TEXT, "channel": CHANNEL},
    examples=["THEN The report is ready. is posted to the channel {config.channel}"],
    drivers={"slack": ["chat_post_message"]},
    rules={"text": "required", "channel": "required"},
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def post_message(ctx: Any, text: str, channel: str) -> Result:
    """Post a message to a channel of Slack. It is never repeated, because that would post it
    twice."""
    return post(ctx, text, channel)
