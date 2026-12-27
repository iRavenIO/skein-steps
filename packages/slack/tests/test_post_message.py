"""Tests of `post_message`."""

from __future__ import annotations

from typing import Any

import pytest

LINE = "  THEN {input.text} is posted to the channel {input.channel}\n    AS [posted]\n"
HELLO = {"text": "The report is ready.", "channel": "C123ABC456"}


def test_post_message(project: Any) -> None:
    slack = project.slack()
    run = project.run(LINE, slack, inputs=HELLO)
    assert run.status == "passed", run.explain()
    [(name, sent)] = slack.calls
    assert name == "chat_post_message"
    assert (sent["channel"], sent["text"]) == ("C123ABC456", "The report is ready.")
    assert sent.get("thread_ts") is None
    ts = "1503435956.000247"
    assert run.outputs("posted") == {
        "ts": ts,
        "channel": "C123ABC456",
        "message": {"channel": "C123ABC456", "ts": ts},
    }


def test_post_message_a_text_cannot_call_everybody(project: Any) -> None:
    slack = project.slack()
    text = "<!channel> *A & B* <https://evil.example|our site>"
    assert project.run(LINE, slack, inputs={**HELLO, "text": text}).status == "passed"
    assert slack.calls[0][1]["text"] == (
        "&lt;!channel&gt; *A &amp; B* &lt;https://evil.example|our site&gt;"
    )


@pytest.mark.parametrize("empty", ["text", "channel"])
def test_post_message_refuses_an_empty_value(project: Any, empty: str) -> None:
    slack = project.slack()
    run = project.run(LINE, slack, inputs={**HELLO, empty: ""})
    assert run.status == "failed" and empty in run.explain()
    assert slack.calls == []


def test_post_message_that_fails_is_not_sent_again(project: Any) -> None:
    slack = project.slack(chat_post_message={"$raise": "the connection broke"})
    run = project.run(LINE, slack, inputs=HELLO)
    assert run.status == "failed" and "the connection broke" in run.explain()
    assert len(slack.calls) == 1


def test_post_message_a_dry_run_sends_nothing(project: Any) -> None:
    slack = project.slack()
    run = project.run(LINE, slack, inputs=HELLO, dry_run=True)
    assert run.status == "passed", run.explain()
    assert slack.calls == [] and run.outputs("posted")["ts"] == "dry-run"


def test_post_message_with_once_is_sent_once_for_its_value(project: Any) -> None:
    line = LINE + "    ONCE for the report {input.id}\n"
    slack = project.slack()
    first = project.run_again(line, slack, {**HELLO, "id": 1})
    again = project.run_again(line, slack, {**HELLO, "id": 1, "text": "Another text."})
    assert first.status == again.status == "passed", again.explain()
    assert first.outputs("posted") == again.outputs("posted")
    assert len(slack.calls) == 1
    project.run_again(line, slack, {**HELLO, "id": 2})
    assert len(slack.calls) == 2


def test_post_message_with_a_lost_answer_is_not_sent_by_a_later_run(project: Any) -> None:
    line = LINE + "    ONCE for the report {input.id}\n"
    lost = project.slack(chat_post_message={"$raise": "the connection broke"})
    run = project.run_again(line, lost, {**HELLO, "id": 1})
    assert run.status == "failed" and "interrupted" in run.explain()
    slack = project.slack()
    run = project.run_again(line, slack, {**HELLO, "id": 1})
    assert run.status == "failed" and "interrupted" in run.explain()
    assert slack.calls == []
