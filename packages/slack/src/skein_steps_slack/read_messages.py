"""`GIVEN the messages of the channel {channel} since {time}`: read a channel."""

from __future__ import annotations

import json
import re
from datetime import UTC, datetime, timedelta
from typing import Any

from skein import File, Result, given

from skein_steps_slack.posting import CHANNEL

TS = re.compile(r"[0-9]+\.[0-9]{6}")
START = datetime(1970, 1, 1, tzinfo=UTC)


@given(
    "the messages of the channel {channel} since {time}",
    params={
        "channel": CHANNEL,
        "time": "A date or a time as in ISO 8601, in UTC when it names no zone, or the `ts` of a "
        "message.",
    },
    examples=["GIVEN the messages of the channel {config.channel} since 2026-12-01"],
    drivers={"slack": ["conversations_history"]},
    rules={"channel": "required"},
    outputs={"file": File, "count": int},
)
def read_messages(ctx: Any, channel: str, time: str) -> Result:
    """Read the messages of a channel after a time, as a file of JSON lines, the oldest first. The
    replies in a thread are not among them."""
    try:
        oldest = _ts(time.strip())
    except ValueError:
        return Result.fail(f"{time!r} is no time: write it as 2026-12-01 or 2026-12-01T09:30:00Z")
    answer = ctx.drivers.slack.conversations_history(channel, oldest=oldest)
    messages = sorted(answer["messages"], key=lambda message: str(message["ts"]))
    target = ctx.workdir / "messages.jsonl"
    with target.open("wb") as file:
        for message in messages:
            # Slack leaves the channel out, and a reply needs it.
            line = json.dumps({**message, "channel": channel}, ensure_ascii=False)
            file.write(line.encode("utf-8", "backslashreplace") + b"\n")
    return Result(0, outputs={"file": File(target), "count": len(messages)})


def _ts(time: str) -> str:
    """A time as Slack writes it: seconds, a dot and six digits. Never a float, which loses some."""
    if TS.fullmatch(time):
        return time
    at = datetime.fromisoformat(time)
    since = (at if at.tzinfo else at.replace(tzinfo=UTC)) - START
    seconds = since // timedelta(seconds=1)
    return f"{seconds}.{since.microseconds:06d}"
