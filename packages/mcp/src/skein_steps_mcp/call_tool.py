"""`WHEN the tool {name} is called`: any tool."""

from __future__ import annotations

from typing import Any

from skein import Result, when

from skein_steps_mcp.calling import DRY_OUTPUTS, NAME, OUTPUTS, called


@when(
    "the tool {name} is called",
    params={"name": NAME},
    examples=["WHEN the tool save_note is called"],
    drivers={"mcp": ["call"]},
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def call_tool(
    ctx: Any, name: str, text: str = "", table: list[dict[str, Any]] | None = None
) -> Result:
    """Call a tool of an MCP server. It is never repeated, because it may change something. The
    arguments are the doc string of the line, as JSON or YAML, or a table with one row."""
    return called(ctx, "call", name, text, table)
