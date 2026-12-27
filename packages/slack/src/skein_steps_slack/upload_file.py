"""`THEN the file {file:file} is uploaded to the channel {channel}`: show a file."""

from __future__ import annotations

from typing import Any

from skein import File, Result, then

from skein_steps_slack.posting import CHANNEL


@then(
    "the file {file:file} is uploaded to the channel {channel}",
    params={"file": "The file. It keeps its name.", "channel": CHANNEL},
    examples=["THEN the file out/report.pdf is uploaded to the channel {config.channel}"],
    drivers={"slack": ["files_upload"]},
    rules={"channel": "required"},
    outputs={"id": str},
    dry_outputs={"id": "dry-run"},
)
def upload_file(ctx: Any, file: File, channel: str) -> Result:
    """Upload a file to Slack and show it in a channel. It is never repeated, because that would
    show it twice."""
    answer = ctx.drivers.slack.files_upload(str(file.path), channel=channel)
    return Result(0, outputs={"id": answer["files"][0]["id"]})
