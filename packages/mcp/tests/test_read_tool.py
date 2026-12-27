"""Tests of `read_tool`. What it shares with `call_tool` is in `test_call_tool.py`."""

from __future__ import annotations

from typing import Any

WEATHER = {"text": "21 degrees", "data": {"temperature": 21}, "content": []}
LINE = (
    "  GIVEN the tool get_weather is read\n"
    '    """\n    city: {input.city}\n    """\n'
    "    AS [weather]\n"
)


def test_read_tool_uses_the_call_for_reading(project: Any) -> None:
    server = project.server(call_read=WEATHER)
    run = project.run(LINE, server, inputs={"city": "Paris"})
    assert run.status == "passed", run.explain()
    [(name, given)] = server.calls
    assert name == "call_read"
    assert (given["tool"], given["arguments"]) == ("get_weather", {"city": "Paris"})
    assert run.outputs("weather")["data"] == {"temperature": 21}
    assert project.content(run, "weather") == WEATHER


def test_read_tool_with_a_table(project: Any) -> None:
    server = project.server(call_read=WEATHER)
    run = project.run(
        "  GIVEN the tool get_weather is read\n    | city |\n    | {input.city} |\n",
        server,
        inputs={"city": "Paris: the city"},
    )
    assert run.status == "passed", run.explain()
    assert server.calls[0][1]["arguments"] == {"city": "Paris: the city"}


def test_read_tool_runs_in_a_dry_run(project: Any) -> None:
    server = project.server(call_read=WEATHER)
    run = project.run(LINE, server, inputs={"city": "Paris"}, dry_run=True)
    assert run.status == "passed", run.explain()
    assert run.outputs("weather")["text"] == "21 degrees"
