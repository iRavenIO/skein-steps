"""`THEN the email {body} is sent to {to} with subject {subject} with the files {files:files}`."""

from __future__ import annotations

from typing import Any

from skein import File, Result, then

from skein_steps_email.sending import (
    BODY,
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
    "the email {body} is sent to {to} with subject {subject} with the files {files:files}",
    params={"body": BODY, **PARAMS, "files": FILES},
    examples=[
        "THEN the email {note.text} is sent to {config.boss} with subject The report "
        "with the files out/*.pdf"
    ],
    drivers=DRIVERS,
    rules=RULES,
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
    once=ONCE,
)
def send_email_with_files(ctx: Any, body: str, to: str, subject: str, files: list[File]) -> Result:
    """Send a message with files to one address."""
    return send(ctx, to, subject, body, files)
