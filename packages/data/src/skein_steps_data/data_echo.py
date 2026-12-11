"""One step per file. Replace this with your step."""

from typing import Any

from skein import Result, then


@then(
    "data echo {text}",
    params={"text": "The text to give back."},
    outputs={"text": str},
    examples=["THEN data echo hello"],
)
def data_echo(ctx: Any, text: str) -> Result:
    """Give the text back as an output."""
    ctx.log.info("echo", length=len(text))
    return Result(0, outputs={"text": text})
