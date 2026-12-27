"""What `call_tool` and `read_tool` share: the call, and its answer as outputs and as a file."""

from __future__ import annotations

import json
from typing import Any

from skein import File, Result

from skein_steps_mcp.arguments import BadArguments, arguments

LIMIT = 64 * 1024  # bytes of `text` and `data` together; a larger answer is only in the file

NAME = "The name of the tool, as the server gives it."
OUTPUTS: dict[str, Any] = {"text": str, "data": dict, "file": File, "only_in_file": bool}
DRY_OUTPUTS: dict[str, Any] = {
    "text": "",
    "data": {},
    "file": File("result.json"),
    "only_in_file": False,
}


def called(
    ctx: Any, capability: str, name: str, text: str, table: list[dict[str, Any]] | None
) -> Result:
    """Call a tool with the arguments of the line."""
    try:
        given = arguments(text, table)
    except BadArguments as error:
        return Result.fail(str(error))
    return _answered(ctx, getattr(ctx.drivers.mcp, capability)(name, given))


def _answered(ctx: Any, found: dict[str, Any]) -> Result:
    """The answer as outputs. It never fails on what the server sent: the tool has done its work."""
    target = ctx.workdir / "result.json"
    # Half a character, which UTF-8 cannot hold, stays as its JSON escape.
    target.write_bytes(_json(found).encode("utf-8", "backslashreplace"))
    text, data = found["text"], found["data"]
    if not isinstance(data, dict):
        data = {}
    try:
        only_in_file = len(_json([text, data]).encode("utf-8")) > LIMIT
    except UnicodeEncodeError:
        only_in_file = True
    return Result(
        0,
        outputs={
            "text": "" if only_in_file else text,
            "data": {} if only_in_file else data,
            "file": File(target),
            "only_in_file": only_in_file,
        },
    )


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)
