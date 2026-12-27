"""`THEN the email is sent to {to} with subject {subject} with the files {files:files}`, with the
message as the doc string."""

from __future__ import annotations

from typing import Any

from skein import File, Result, then

from skein_steps_email.sending import (
    DRIVERS,
    DRY_OUTPUTS,
    FILES,
    ONCE,
    OUTPUTS,
    PARAMS,
    RULES,
    send,
)


@then(
    "the email is sent to {to} with subject {subject} with the files {files:files}",
    params={**PARAMS, "files": FILES},
    examples=[
        "THEN the email is sent to {config.boss} with subject Report with the files out/*.pdf"
    ],
    drivers=DRIVERS,
    rules=RULES,
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
    once=ONCE,
)
def send_email_text_with_files(
    ctx: Any, to: str, subject: str, files: list[File], text: str = ""
) -> Result:
    """Send the doc string of the line as a message, with files, to one address."""
    return send(ctx, to, subject, text, files)
