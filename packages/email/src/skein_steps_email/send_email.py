"""`THEN the email {body} is sent to {to} with subject {subject}`."""

from __future__ import annotations

from typing import Any

from skein import Result, then

from skein_steps_email.sending import (
    BODY,
    DRIVERS,
    DRY_OUTPUTS,
    ONCE,
    OUTPUTS,
    PARAMS,
    RULES,
    send,
)


@then(
    "the email {body} is sent to {to} with subject {subject}",
    params={"body": BODY, **PARAMS},
    examples=["THEN the email {answer.text} is sent to {ticket.email} with subject Your question"],
    drivers=DRIVERS,
    rules=RULES,
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
    once=ONCE,
)
def send_email(ctx: Any, body: str, to: str, subject: str) -> Result:
    """Send a message to one address. The id is the one the mail server took, not a proof that
    the message arrived."""
    return send(ctx, to, subject, body)
