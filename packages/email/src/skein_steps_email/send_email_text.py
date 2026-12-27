"""`THEN the email is sent to {to} with subject {subject}`, with the message as the doc string."""

from __future__ import annotations

from typing import Any

from skein import Result, then

from skein_steps_email.sending import DRIVERS, DRY_OUTPUTS, ONCE, OUTPUTS, PARAMS, RULES, send


@then(
    "the email is sent to {to} with subject {subject}",
    params=PARAMS,
    examples=["THEN the email is sent to {ticket.email} with subject We got your question"],
    drivers=DRIVERS,
    rules=RULES,
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
    once=ONCE,
)
def send_email_text(ctx: Any, to: str, subject: str, text: str = "") -> Result:
    """Send the doc string of the line as a message to one address."""
    return send(ctx, to, subject, text)
