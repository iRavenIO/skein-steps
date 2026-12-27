"""Tells the team what became of the tickets of a run.

It is a step of this project, because only this flow knows what its rows mean: the address of an
issue, the id of a mail, or nothing for a ticket that failed."""

from typing import Any

from skein import Result, then


@then(
    "the summary of {rows:file} is posted to the channel {channel}",
    params={
        "rows": "A file with one row per ticket: the address of an issue or the id of a mail.",
        "channel": "The id of a channel of Slack.",
    },
    examples=["THEN the summary of {rows.file} is posted to the channel {config.channel}"],
    drivers={"files": ["rows"], "slack": ["chat_post_message"]},
    outputs={"text": str},
    dry_outputs={"text": ""},
)
def post_summary(ctx: Any, rows: Any, channel: str) -> Result:
    """Post how many tickets were answered, went to a person, and failed."""
    found = list(ctx.drivers.files.rows(str(rows.path)))
    failed = sum(row is None for row in found)
    person = sum(str(row).startswith("https://") for row in found)
    answered = len(found) - failed - person
    text = (
        f"{len(found)} tickets: {answered} answered by email, {person} with a person, "
        f"{failed} failed."
    )
    ctx.drivers.slack.chat_post_message(channel, text)
    return Result(0, outputs={"text": text})
