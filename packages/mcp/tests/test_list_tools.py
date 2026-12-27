"""Tests of `list_tools`."""

from __future__ import annotations

from typing import Any

TOOLS = [
    {"name": "get_weather", "inputSchema": {"type": "object"}},
    {"name": "save_note", "inputSchema": {"type": "object"}},
]
LINE = "  GIVEN the tools of the server\n    AS [server]\n"


def test_list_tools_gives_the_tools_and_their_names(project: Any) -> None:
    server = project.server(tools=TOOLS)
    run = project.run(LINE, server)
    assert run.status == "passed", run.explain()
    assert run.outputs("server") == {"tools": TOOLS, "names": ["get_weather", "save_note"]}


def test_list_tools_runs_in_a_dry_run(project: Any) -> None:
    run = project.run(LINE, project.server(tools=TOOLS), dry_run=True)
    assert run.status == "passed", run.explain()
    assert run.outputs("server")["names"] == ["get_weather", "save_note"]
