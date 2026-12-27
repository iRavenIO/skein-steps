"""Tests of `get_response`, and of the outputs and the headers that every step here has."""

from __future__ import annotations

import json
from typing import Any

import pytest

from skein_steps_http.answers import LIMIT

LINE = "  GIVEN the response of GET /notes/{input.id}\n    AS [note]\n"


def ask(project: Any, answer: Any, **options: Any) -> Any:
    run = project.run(LINE, project.service(get=answer), inputs={"id": 7}, **options)
    assert run.status == "passed", run.explain()
    return run


def test_get_response_of_json_gives_the_text_and_the_file(project: Any) -> None:
    service = project.service(get={"id": 7, "text": "Café"})
    run = project.run(LINE, service, inputs={"id": 7})
    assert run.status == "passed", run.explain()
    [(name, sent)] = service.calls
    assert name == "get" and sent["path"] == "/notes/7"
    note = run.outputs("note")
    assert note["body"] == '{"id": 7, "text": "Café"}'
    assert note["only_in_file"] is False
    assert note["file"]["$file"].endswith("/response.json")
    assert project.content(run, "note") == note["body"].encode()


def test_get_response_of_text_is_the_text(project: Any) -> None:
    run = ask(project, "A plain page.")
    note = run.outputs("note")
    assert (note["body"], note["only_in_file"]) == ("A plain page.", False)
    assert note["file"]["$file"].endswith("/response.txt")
    assert project.content(run, "note") == b"A plain page."


def test_get_response_of_bytes_is_only_in_the_file(project: Any) -> None:
    run = ask(project, b"\x89PNG\x00")
    note = run.outputs("note")
    assert (note["body"], note["only_in_file"]) == ("", True)
    assert note["file"]["$file"].endswith("/response.bin")
    assert project.content(run, "note") == b"\x89PNG\x00"


def test_get_response_without_a_body(project: Any) -> None:
    run = ask(project, None)
    note = run.outputs("note")
    assert (note["body"], note["only_in_file"]) == ("", False)
    assert project.content(run, "note") == b""


def test_get_response_up_to_the_limit_is_an_output_and_above_it_only_a_file(project: Any) -> None:
    just = ask(project, "x" * LIMIT).outputs("note")
    assert len(just["body"]) == LIMIT and just["only_in_file"] is False
    run = ask(project, ["é" * (LIMIT // 2)])  # fewer letters than the limit, but more bytes
    note = run.outputs("note")
    assert (note["body"], note["only_in_file"]) == ("", True)
    assert json.loads(project.content(run, "note")) == ["é" * (LIMIT // 2)]


def test_get_response_with_half_a_character_is_kept(project: Any) -> None:
    run = ask(project, {"text": "\ud83d"})
    assert json.loads(project.content(run, "note")) == {"text": "\ud83d"}
    assert run.outputs("note")["body"] == '{"text": "\\ud83d"}'


def test_a_flow_routes_on_an_answer_that_is_only_in_the_file(project: Any) -> None:
    body = (
        "  GIVEN the response of GET /report\n    AS [report]\n"
        "    ON the answer is [only_in_file]\n      GO and stop there [Large]\n"
        "  RETURN {report.body}\n\n"
        "  SCENARIO: Large\n    RETURN {report.file}\n"
    )
    run = project.run(body, project.service(get="x" * (LIMIT + 1)))
    assert run.status == "passed", run.explain()
    assert len(project.content(run, "report")) == LIMIT + 1


def test_get_response_runs_in_a_dry_run(project: Any) -> None:
    assert ask(project, "yes", dry_run=True).outputs("note")["body"] == "yes"


def test_get_response_that_fails_has_the_message_of_the_driver(project: Any) -> None:
    service = project.service(get={"$raise": "no connection to the service"})
    run = project.run(LINE, service, inputs={"id": 7})
    assert run.status == "failed" and "no connection to the service" in run.explain()


def test_a_list_in_an_answer_is_the_items_of_an_outline(project: Any) -> None:
    body = (
        "  GIVEN the response of GET /notes\n    AS [notes]\n"
        "  RUN the notes one after another [Note]\n    AS [done]\n\n"
        "  SCENARIO OUTLINE: Note\n"
        "    GIVEN the response of GET /notes/{note.id}\n      AS [one]\n"
        "    RETURN {one.body}\n\n"
        "    PER [note] IN {notes.file}\n"
    )
    service = project.service(get={"$sequence": [[{"id": 1}, {"id": 2}], "first", "second"]})
    run = project.run(body, service)
    assert run.status == "passed", run.explain()
    assert [given["path"] for _, given in service.calls] == ["/notes", "/notes/1", "/notes/2"]
    assert run.outputs("done")["results"] == ["first", "second"]


def test_get_response_gives_the_status_and_the_data(project: Any) -> None:
    note = ask(project, project.whole({"id": 7, "tags": ["home"]}, status=203)).outputs("note")
    assert (note["status"], note["json"]) == (203, {"id": 7, "tags": ["home"]})


@pytest.mark.parametrize("data", [[1, None], [], {}, 7, 0.5, False])
def test_get_response_any_json_value_is_the_output_json(project: Any, data: Any) -> None:
    assert ask(project, data).outputs("note")["json"] == data


def test_get_response_a_text_is_data_only_when_the_service_calls_it_json(project: Any) -> None:
    plain = project.whole("done", content_type="text/plain")
    assert ask(project, plain).outputs("note")["json"] is None
    data = project.whole("done", content_type="application/json; charset=utf-8")
    note = ask(project, data).outputs("note")
    assert (note["json"], note["body"]) == ("done", "done")


@pytest.mark.parametrize(
    "answer", [None, b"\x00", ["x" * LIMIT], {"text": "\ud83d"}, [float("nan")]]
)
def test_get_response_without_data_for_an_output_has_no_json(project: Any, answer: Any) -> None:
    assert ask(project, answer).outputs("note")["json"] is None


def test_a_flow_uses_a_value_of_the_answer(project: Any) -> None:
    body = (
        "  GIVEN the response of GET /me\n    AS [me]\n"
        "  GIVEN the response of GET /users/{me.json.id}\n    AS [user]\n"
        "  RETURN {user.json.name}\n"
    )
    service = project.service(get={"$sequence": [{"id": 7}, {"name": "Ann"}]})
    run = project.run(body, service)
    assert run.status == "passed", run.explain()
    assert [given["path"] for _, given in service.calls] == ["/me", "/users/7"]


def with_headers(text: str) -> str:
    lines = "".join(f"    {line}\n" for line in text.split("\n"))
    return f'  GIVEN the response of GET /notes\n    """\n{lines}    """\n    AS [notes]\n'


def test_get_response_sends_every_header_as_it_is_written(project: Any) -> None:
    service = project.service(get=None)
    text = "Accept: text/csv\nX-Version: 1.10\nX-Draft: true\nX-Since: 2026-12-01\nX-None:"
    run = project.run(with_headers(text), service)
    assert run.status == "passed", run.explain()
    assert service.calls[0][1]["headers"] == {
        "Accept": "text/csv",
        "X-Version": "1.10",
        "X-Draft": "true",
        "X-Since": "2026-12-01",
        "X-None": "",
    }


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("Accept", "maps headers to values"),
        ("- Accept", "maps headers to values"),
        ("Accept: [a, b]", "the header Accept needs one text"),
        ("? [a]\n: b", "the headers are not YAML"),
        ('X-Key: "abc123', "the headers are not YAML"),
    ],
)
def test_get_response_refuses_a_doc_string_that_is_no_headers(
    project: Any, text: str, message: str
) -> None:
    service = project.service(get=None)
    run = project.run(with_headers(text), service)
    assert run.status == "failed" and message in run.explain()
    assert service.calls == []
