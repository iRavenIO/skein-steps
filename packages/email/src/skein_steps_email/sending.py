"""What the four steps share: the texts of the catalog, and the call."""

from __future__ import annotations

from typing import Any

from skein import File, Result

ONCE = "{to} {subject}"  # the natural key: one message with this subject to this address
DRIVERS = {"email": ["send"]}
OUTPUTS: dict[str, Any] = {"id": str}
DRY_OUTPUTS = {"id": "dry-run"}
RULES = {"to": "required", "subject": "required"}
PARAMS = {
    "to": "One address: `ann@example.com` or `Ann Lee <ann@example.com>`.",
    "subject": "The subject, one line.",
}
BODY = "The text of the message."
FILES = "The files to attach: a glob, or a list of files."


def send(ctx: Any, to: str, subject: str, body: str, files: list[File] | None = None) -> Result:
    """Send one message to one address."""
    if not body.strip():
        return Result.fail("the message has no text: write it in the line or as its doc string")
    if files is not None and not files:
        return Result.fail("there is no file to attach")
    paths = None if files is None else [str(file.path) for file in files]
    sent = ctx.drivers.email.send(to, subject, body, attachments=paths)
    return Result(0, outputs={"id": sent["id"]})
