"""What every step here gives back: the answer of the service."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from skein import File, Result

LIMIT = 64 * 1024  # bytes; a larger answer is only in the file

OUTPUTS: dict[str, Any] = {
    "status": int,
    "body": str,
    "json": object,
    "file": File,
    "only_in_file": bool,
}
DRY_OUTPUTS: dict[str, Any] = {
    "status": 200,
    "body": "",
    "json": None,
    "file": File("response.json"),
    "only_in_file": False,
}


def answered(ctx: Any, answer: Mapping[str, Any]) -> Result:
    """The whole answer of the driver as the outputs. Its body is data, a text, bytes or nothing.
    This never fails on what the service sent: the request was made, and may have changed
    something."""
    data = answer["body"]
    if isinstance(data, bytes):
        name, content = "response.bin", data
    elif data is None or isinstance(data, str):
        name, content = "response.txt", (data or "").encode("utf-8", "replace")
    else:
        # Half a character, which UTF-8 cannot hold, stays as its JSON escape.
        text = json.dumps(data, ensure_ascii=False)
        name, content = "response.json", text.encode("utf-8", "backslashreplace")
    only_in_file = isinstance(data, bytes) or len(content) > LIMIT
    target = ctx.workdir / name
    target.write_bytes(content)
    ctx.log.info("answered", status=answer["status"], bytes=len(content))
    outputs = {
        "status": answer["status"],
        "body": "" if only_in_file else content.decode("utf-8"),
        "json": None if only_in_file else _value(data, answer["headers"]),
        "file": File(target),
        "only_in_file": only_in_file,
    }
    return Result(0, outputs=outputs)


def _value(data: Any, headers: Mapping[str, str]) -> Any:
    """The data of a JSON answer, or None. A text is data only when the service calls it JSON."""
    if isinstance(data, str) and "json" not in headers.get("content-type", "").lower():
        return None
    try:
        json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8")
    except ValueError:  # half a character or NaN, which an output cannot hold
        return None
    return data
