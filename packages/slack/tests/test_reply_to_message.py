"""Tests of `reply_to_message`."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

LINE = "  THEN Done. is posted as a reply to {input.message}\n    AS [reply]\n"
FIRST = {"channel": "C123ABC456", "ts": "1503435956.000247"}


def test_reply_to_a_message_of_the_flow_and_to_its_reply(project: Any) -> None:
    body = (
        "  THEN Working on it. is posted to the channel C123ABC456\n    AS [posted]\n"
        "  THEN Half of it <done> is posted as a reply to {posted.message}\n    AS [half]\n"
        "  THEN All done. is posted as a reply to {half.message}\n    AS [reply]\n"
    )
    channel, ts, second = FIRST["channel"], FIRST["ts"], "1503435957.000100"
    sent = [{"ok": True, "channel": channel, "ts": at} for at in (ts, second, "1503435958.000100")]
    slack = project.slack(chat_post_message={"$sequence": sent})
    run = project.run(body, slack)
    assert run.status == "passed", run.explain()
    assert [(given["channel"], given.get("thread_ts")) for _, given in slack.calls] == [
        (channel, None),
        (channel, ts),
        (channel, ts),  # a reply to a reply is in the same thread
    ]
    assert slack.calls[1][1]["text"] == "Half of it &lt;done&gt;"
    assert run.outputs("half") == {
        "ts": second,
        "channel": channel,
        "message": {"channel": channel, "ts": second, "thread_ts": ts},
    }


def test_reply_to_each_message_that_was_read(project: Any) -> None:
    body = (
        "  GIVEN the messages of the channel C123ABC456 since 2017-12-01\n    AS [read]\n"
        "  RUN the answer to each of them [Answer]\n\n"
        "  SCENARIO OUTLINE: Answer\n"
        "    THEN We saw it. is posted as a reply to {message}\n\n"
        "    PER [message] IN {read.file}\n"
    )
    slack = project.slack()
    run = project.run(body, slack)
    assert run.status == "passed", run.explain()
    posted = [given for name, given in slack.calls if name == "chat_post_message"]
    assert [(given["channel"], given["thread_ts"]) for given in posted] == [
        ("C123ABC456", "1512085950.000216"),
        ("C123ABC456", "1512104434.000490"),
    ]


def test_two_runs_reply_once_to_each_message(project: Any) -> None:
    readme = (Path(__file__).parent.parent / "README.md").read_text()
    [_, flow] = [part.partition("```")[0] for part in readme.split("```skein\n")[1:]]
    body = flow.partition("\n\n")[2].replace("{config.channel}", "C123ABC456")
    slack = project.slack()
    for _ in range(2):
        run = project.run_again(body, slack, {"since": "2017-12-01"})
        assert run.status == "passed", run.explain()
    names = [name for name, _ in slack.calls]
    assert names.count("conversations_history") == 2 and names.count("chat_post_message") == 2


@pytest.mark.parametrize(
    "message",
    [
        "1503435956.000247",
        {"ts": FIRST["ts"]},
        {**FIRST, "ts": 1503435956.000247},
        {**FIRST, "channel": ""},
    ],
)
def test_reply_to_something_that_is_no_message_is_refused(project: Any, message: Any) -> None:
    slack = project.slack()
    run = project.run(LINE, slack, inputs={"message": message})
    assert run.status == "failed" and "`channel` and `ts`" in run.explain()
    assert slack.calls == []


def test_reply_to_message_a_dry_run_sends_nothing(project: Any) -> None:
    slack = project.slack()
    run = project.run(LINE, slack, inputs={"message": FIRST}, dry_run=True)
    assert run.status == "passed", run.explain()
    assert slack.calls == [] and run.outputs("reply")["channel"] == "dry-run"
