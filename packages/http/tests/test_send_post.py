"""Tests of `send_post`."""

from __future__ import annotations

from typing import Any


def test_send_post(project: Any, sending: Any) -> None:
    sending(project, "POST")


def test_a_failed_send_post_is_not_made_again(project: Any, made_once: Any) -> None:
    made_once(project, "POST")


def test_send_post_with_once_is_made_once_for_its_value(project: Any) -> None:
    service = project.service(post={"$sequence": [{"id": 8}, {"id": 9}]})
    body = (
        "  RUN the notes one after another [Note]\n\n"
        "  SCENARIO OUTLINE: Note\n"
        "    WHEN {input.text} is sent with POST to /notes/{number}\n      AS [sent]\n"
        "      ONCE for the note {number}\n\n"
        "    PER [number] IN {input.numbers}\n"
    )
    run = project.run(body, service, inputs={"text": "Hi", "numbers": [1, 1, 2]})
    assert run.status == "passed", run.explain()
    assert [given["path"] for _, given in service.calls] == ["/notes/1", "/notes/2"]


def test_send_post_with_a_lost_answer_is_not_made_by_a_later_run(project: Any) -> None:
    line = (
        "  WHEN {input.text} is sent with POST to /notes\n    AS [sent]\n"
        "    ONCE for the note {input.id}\n"
    )
    inputs = {"text": "Hi", "id": 1}
    lost = project.service(post={"$raise": "the connection broke"})
    run = project.run_again(line, lost, inputs)
    assert run.status == "failed" and "interrupted" in run.explain()
    service = project.service(post={"id": 8})
    run = project.run_again(line, service, inputs)
    assert run.status == "failed" and "interrupted" in run.explain()
    assert service.calls == []
