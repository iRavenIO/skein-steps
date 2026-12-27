"""`GIVEN the tool {name} is read`: a tool that only reads."""

from __future__ import annotations

from typing import Any

from skein import Result, given

from skein_steps_mcp.calling import NAME, OUTPUTS, called


@given(
    "the tool {name} is read",
    params={"name": NAME},
    examples=["GIVEN the tool get_weather is read"],
    drivers={"mcp": ["call_read"]},
    outputs=OUTPUTS,
)
def read_tool(
    ctx: Any, name: str, text: str = "", table: list[dict[str, Any]] | None = None
) -> Result:
    """Call a tool that the MCP server marks as read-only; any other tool is refused. The
    arguments are the doc string of the line, as JSON or YAML, or a table with one row."""
    return called(ctx, "call_read", name, text, table)
