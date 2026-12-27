"""Tests of `send_email`, and of what all steps here share."""

from __future__ import annotations

from typing import Any

import pytest
from skein.testing import fake, run_flow
from skein_drivers_email import Email

LINE = (
    "  THEN the email {input.text} is sent to {input.to} with subject {input.subject}\n"
    "    AS [mail]\n"
)
MAIL = {"text": "Hello Ann,\nit works.", "to": "ann@example.com", "subject": "Re: Login"}


def test_send_email_sends_the_message_and_gives_its_id(project: Any) -> None:
    server = project.server("<7@example.com>")
    run = project.run(LINE, server, inputs=MAIL)
    assert run.status == "passed", run.explain()
    assert run.outputs("mail") == {"id": "<7@example.com>"}
    [(name, sent)] = server.calls
    assert name == "send"
    assert (sent["to"], sent["subject"], sent["body"]) == (
        "ann@example.com",
        "Re: Login",
        "Hello Ann,\nit works.",
    )
    assert sent.get("attachments") is None


def test_send_email_written_in_the_line(project: Any) -> None:
    server = project.server()
    run = project.run(
        "  THEN the email It works again. is sent to ann@example.com with subject Re: Login\n",
        server,
    )
    assert run.status == "passed", run.explain()
    [(_, sent)] = server.calls
    assert (sent["body"], sent["subject"]) == ("It works again.", "Re: Login")


@pytest.mark.parametrize("empty", ["text", "to", "subject"])
def test_send_email_sends_nothing_when_a_part_is_empty(project: Any, empty: str) -> None:
    server = project.server()
    run = project.run(LINE, server, inputs={**MAIL, empty: ""})
    assert run.status == "failed"
    assert server.calls == []


@pytest.mark.parametrize(
    "to", ["ann@example.com, eve@example.com", "ann@example.com\nBcc: eve@example.com"]
)
def test_send_email_an_address_cannot_add_a_recipient(project: Any, to: str) -> None:
    run = project.run(LINE, project.server(), inputs={**MAIL, "to": to})
    assert run.status == "failed" and "not one address" in run.explain()


def test_send_email_that_fails_is_not_sent_again(project: Any) -> None:
    server = fake(Email, answers={"send": {"$raise": "the connection broke"}})
    run = project.run(LINE, server, inputs=MAIL)
    assert run.status == "failed" and "the connection broke" in run.explain()
    assert len(server.calls) == 1


def test_send_email_a_dry_run_sends_nothing(project: Any) -> None:
    server = project.server()
    run = project.run(LINE, server, inputs=MAIL, dry_run=True)
    assert run.status == "passed", run.explain()
    assert server.calls == [] and run.outputs("mail") == {"id": "dry-run"}


def test_send_email_once_is_once_for_the_address_and_the_subject(project: Any) -> None:
    line = LINE + "    ONCE for this address and subject\n"
    server = project.server()
    first = project.run_again(line, server, MAIL)
    again = project.run_again(line, server, {**MAIL, "text": "Another text."})
    assert first.outputs("mail") == again.outputs("mail") == {"id": "<1@example.com>"}
    assert len(server.calls) == 1
    for other in ({"subject": "Re: Printer"}, {"to": "ben@example.com"}):
        assert project.run_again(line, server, {**MAIL, **other}).status == "passed"
    assert [(sent["to"], sent["subject"]) for _, sent in server.calls] == [
        ("ann@example.com", "Re: Login"),
        ("ann@example.com", "Re: Printer"),
        ("ben@example.com", "Re: Login"),
    ]


def test_send_email_with_a_lost_answer_is_not_sent_by_a_later_run(project: Any) -> None:
    line = LINE + "    ONCE for this address and subject\n"
    lost = fake(Email, answers={"send": {"$raise": "the connection broke"}})
    run = project.run_again(line, lost, MAIL)
    assert run.status == "failed" and "interrupted" in run.explain()
    server = project.server()
    run = project.run_again(line, server, MAIL)
    assert run.status == "failed" and "interrupted" in run.explain()
    assert server.calls == []


def test_send_email_without_once_is_sent_in_every_run(project: Any) -> None:
    server = project.server()
    project.run_again(LINE, server, MAIL)
    project.run_again(LINE, server, MAIL)
    assert len(server.calls) == 2


def test_send_email_with_another_binding(project: Any) -> None:
    config = project.root / "skein.toml"
    config.write_text(config.read_text().replace("[drivers.email]", "[drivers.support]"))
    project.write("fixtures/email.yaml", 'answers:\n  send: {id: "<9@example.com>"}\n')
    line = LINE + "    WITH the address of the support [support]\n"
    run = run_flow(project.flow(line), MAIL, root=project.root)
    assert run.status == "passed", run.explain()
    assert run.outputs("mail") == {"id": "<9@example.com>"}
