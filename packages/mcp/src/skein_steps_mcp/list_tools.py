"""`GIVEN the tools of the server`: what an MCP server offers."""

from __future__ import annotations

from typing import Any

from skein import Result, given


@given(
    "the tools of the server",
    examples=["GIVEN the tools of the server"],
    drivers={"mcp": ["tools"]},
    outputs={"tools": list, "names": list[str]},
)
def list_tools(ctx: Any) -> Result:
    """Give every tool of an MCP server as the server describes it, and the names alone."""
    tools = ctx.drivers.mcp.tools()
    return Result(0, outputs={"tools": tools, "names": [tool["name"] for tool in tools]})
