"""Tests of `send_email_text_with_files`: the message is the doc string."""

from __future__ import annotations

from pathlib import Path
from typing import Any

LINE = (
    "  THEN the email is sent to ann@example.com with subject Re: {input.subject} "
    "with the files out/*.txt\n"
)
TEXT = '    """\n    See the files about {input.subject}.\n    """\n'


def test_send_email_text_with_files_has_both(project: Any) -> None:
    project.write("out/a.txt", "a")
    server = project.server()
    run = project.run(LINE + TEXT, server, inputs={"subject": "Login"})
    assert run.status == "passed", run.explain()
    [(_, sent)] = server.calls
    assert (sent["to"], sent["subject"]) == ("ann@example.com", "Re: Login")
    assert sent["body"].strip() == "See the files about Login."
    assert [Path(path).name for path in sent["attachments"]] == ["a.txt"]


def test_send_email_text_with_files_without_a_text_is_not_sent(project: Any) -> None:
    project.write("out/a.txt", "a")
    server = project.server()
    run = project.run(LINE, server, inputs={"subject": "Login"})
    assert run.status == "failed" and "the message has no text" in run.explain()
    assert server.calls == []
