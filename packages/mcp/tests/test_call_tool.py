"""Tests of `call_tool`, and of the arguments and the outputs that `read_tool` has too."""

from __future__ import annotations

from typing import Any

import pytest

from skein_steps_mcp.calling import LIMIT

LINE = "  WHEN the tool save_note is called\n"
NAMED = "    AS [note]\n"
SAVED = {"text": "Saved.", "data": {"id": 8}, "content": [{"type": "text", "text": "Saved."}]}


def doc_string(*lines: str) -> str:
    return "".join(f"    {line}\n" for line in ('"""', *lines, '"""'))


def sent(project: Any, more: str, inputs: dict[str, Any] | None = None) -> Any:
    """The arguments that the server gets from a line."""
    server = project.server(call=SAVED)
    run = project.run(LINE + more, server, inputs=inputs or {})
    assert run.status == "passed", run.explain()
    [(name, given)] = server.calls
    assert (name, given["tool"]) == ("call", "save_note")
    return given["arguments"]


def refused(project: Any, more: str, inputs: dict[str, Any] | None = None) -> str:
    """Why a line fails before the tool is called."""
    server = project.server(call=SAVED)
    run = project.run(LINE + more, server, inputs=inputs or {})
    assert run.status == "failed" and server.calls == []
    return str(run.explain())


def test_call_tool_gives_the_answer_and_the_file(project: Any) -> None:
    run = project.run(LINE + NAMED, project.server(call=SAVED))
    assert run.status == "passed", run.explain()
    note = run.outputs("note")
    assert (note["text"], note["data"], note["only_in_file"]) == ("Saved.", {"id": 8}, False)
    assert project.content(run, "note") == SAVED


def test_call_tool_without_arguments(project: Any) -> None:
    assert sent(project, "") == {}
    assert sent(project, doc_string("# nothing")) == {}


def test_call_tool_with_arguments_as_yaml(project: Any) -> None:
    text = doc_string("text: Buy bread", "tags: [home, food]", "day: 2026-12-24", "count: 2")
    assert sent(project, text) == {
        "text": "Buy bread",
        "tags": ["home", "food"],
        "day": "2026-12-24",  # a date stays a text: JSON has none
        "count": 2,
    }


def test_call_tool_with_arguments_as_json_and_a_reference(project: Any) -> None:
    text = doc_string('{"text": "Buy {input.what}", "count": {input.count}, "done": false}')
    assert sent(project, text, {"what": "bread", "count": 2}) == {
        "text": "Buy bread",
        "count": 2,
        "done": False,
    }


def test_call_tool_with_a_table_takes_each_value_as_it_is(project: Any) -> None:
    table = "    | text | tags | title |\n    | {input.text} | {input.tags} | A note |\n"
    outside = 'x"\nadmin: true'  # in a doc string this text could add an argument
    assert sent(project, table, {"text": outside, "tags": ["a", 1]}) == {
        "text": outside,
        "tags": ["a", 1],
        "title": "A note",
    }


def test_call_tool_refuses_what_is_no_set_of_arguments(project: Any) -> None:
    assert "map names to values" in refused(project, doc_string("just a text"))
    assert "map names to values" in refused(project, doc_string("[1, 2]"))
    assert "neither JSON nor YAML" in refused(project, doc_string('{"text": "a'))
    assert "one row" in refused(project, "    | a |\n    | 1 |\n    | 2 |\n")
    assert "one row" in refused(project, "    | a |\n")


def test_call_tool_without_data_and_with_data_that_is_no_object(project: Any) -> None:
    for data in (None, [1, 2]):
        answer = {"text": "Done.", "data": data, "content": []}
        run = project.run(LINE + NAMED, project.server(call=answer))
        assert run.status == "passed", run.explain()
        assert run.outputs("note")["data"] == {}
        assert project.content(run, "note")["data"] == data


@pytest.mark.parametrize("large", [{"text": "x" * LIMIT}, {"data": {"rows": ["é" * LIMIT]}}])
def test_call_tool_a_large_answer_is_only_in_the_file(project: Any, large: dict[str, Any]) -> None:
    answer = {**SAVED, **large}
    run = project.run(LINE + NAMED, project.server(call=answer))
    assert run.status == "passed", run.explain()
    note = run.outputs("note")
    assert (note["text"], note["data"], note["only_in_file"]) == ("", {}, True)
    assert project.content(run, "note") == answer


def test_call_tool_an_image_does_not_hide_the_text(project: Any) -> None:
    image = {"type": "image", "mimeType": "image/png", "data": "A" * 2 * LIMIT}
    run = project.run(LINE + NAMED, project.server(call={**SAVED, "content": [image]}))
    assert run.status == "passed", run.explain()
    assert run.outputs("note")["text"] == "Saved."
    assert project.content(run, "note")["content"] == [image]


def test_call_tool_with_half_a_character_does_not_fail_after_the_call(project: Any) -> None:
    run = project.run(LINE + NAMED, project.server(call={**SAVED, "text": "a\ud83d"}))
    assert run.status == "passed", run.explain()
    assert run.outputs("note")["only_in_file"] is True
    assert project.content(run, "note")["text"] == "a\ud83d"


def test_call_tool_that_fails_is_not_called_again(project: Any) -> None:
    server = project.server(call={"$raise": "the server is gone"})
    run = project.run(LINE, server)
    assert run.status == "failed" and "the server is gone" in run.explain()
    assert len(server.calls) == 1


def test_call_tool_a_dry_run_calls_nothing(project: Any) -> None:
    server = project.server()
    run = project.run(LINE + NAMED, server, dry_run=True)
    assert run.status == "passed", run.explain()
    assert server.calls == []
    note = run.outputs("note")
    assert (note["text"], note["data"], note["only_in_file"]) == ("", {}, False)
