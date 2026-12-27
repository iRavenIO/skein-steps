"""What the two steps that post share: the outputs, and the call."""

from __future__ import annotations

from typing import Any

from skein import Result

CHANNEL = "The id of a channel, such as `C123ABC456`, or of a user."
TEXT = "The message, in Slack's own markup. `&`, `<` and `>` are shown as they are."
OUTPUTS: dict[str, Any] = {"ts": str, "channel": str, "message": dict}
DRY_OUTPUTS: dict[str, Any] = {
    "ts": "dry-run",
    "channel": "dry-run",
    "message": {"channel": "dry-run", "ts": "dry-run"},
}


def post(ctx: Any, text: str, channel: str, thread: str | None = None) -> Result:
    """Post one message, or a reply in a thread."""
    # Slack reads `<!channel>` as a call to everybody, and `<address|text>` as a link.
    shown = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    answer = ctx.drivers.slack.chat_post_message(channel, shown, thread_ts=thread)
    message = {"channel": answer["channel"], "ts": answer["ts"]}
    if thread is not None:
        message["thread_ts"] = thread
    return Result(0, outputs={"ts": answer["ts"], "channel": answer["channel"], "message": message})
