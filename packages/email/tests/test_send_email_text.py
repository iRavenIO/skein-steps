"""Tests of `send_email_text`: the message is the doc string."""

from __future__ import annotations

from typing import Any

START = "  THEN the email is sent to ann@example.com with subject Re: {input.subject}"
TEXT = '    """\n    Hello Ann,\n\n    we got your question about {input.subject}.\n    """\n'
INPUTS = {"subject": "Login"}
BODY = "Hello Ann,\n\nwe got your question about Login."


def test_send_email_text_sends_the_doc_string_with_its_values(project: Any) -> None:
    server = project.server()
    run = project.run(f"{START}\n{TEXT}", server, inputs=INPUTS)
    assert run.status == "passed", run.explain()
    [(_, sent)] = server.calls
    assert (sent["to"], sent["subject"]) == ("ann@example.com", "Re: Login")
    assert sent["body"].strip() == BODY


def test_send_email_text_without_a_text_is_not_sent(project: Any) -> None:
    server = project.server()
    run = project.run(f"{START}\n", server, inputs=INPUTS)
    assert run.status == "failed" and "the message has no text" in run.explain()
    assert server.calls == []


def test_send_email_text_once_is_once_for_the_address_and_the_subject(project: Any) -> None:
    line = f"{START}\n{TEXT}    AS [mail]\n    ONCE for this address and subject\n"
    server = project.server()
    for _ in range(2):
        run = project.run_again(line, server, INPUTS)
        assert run.outputs("mail") == {"id": "<1@example.com>"}
    assert len(server.calls) == 1
