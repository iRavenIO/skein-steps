"""Tests of `read_messages`."""

from __future__ import annotations

import json
from typing import Any

import pytest

LINE = "  GIVEN the messages of the channel C123ABC456 since {input.time}\n    AS [read]\n"


def rows(project: Any, run: Any) -> list[dict[str, Any]]:
    return [json.loads(line) for line in project.content(run, "read").splitlines()]


def test_read_messages_gives_them_oldest_first_with_their_channel(project: Any) -> None:
    recorded = project.slack().conversations_history("C123ABC456")
    newest_first = sorted(recorded["messages"], key=lambda row: str(row["ts"]), reverse=True)
    slack = project.slack(conversations_history={**recorded, "messages": newest_first})
    run = project.run(LINE, slack, inputs={"time": "2017-11-30T23:00:00Z"})
    assert run.status == "passed", run.explain()
    [(name, asked)] = slack.calls
    assert name == "conversations_history"
    assert (asked["channel"], asked["oldest"]) == ("C123ABC456", "1512082800.000000")
    assert asked.get("limit") is None  # all of them
    found = rows(project, run)
    assert [(row["ts"], row["text"]) for row in found] == [
        ("1512085950.000216", "Is the report ready?"),
        ("1512104434.000490", "Good morning"),
    ]
    assert {row["channel"] for row in found} == {"C123ABC456"}
    assert found[0]["reply_count"] == 1  # the rest is as Slack gives it
    assert run.outputs("read")["count"] == 2


@pytest.mark.parametrize(
    ("time", "oldest"),
    [
        ("2017-12-01", "1512086400.000000"),  # midnight in UTC
        ("2017-12-01T01:00:00", "1512090000.000000"),  # no zone is UTC
        ("2017-12-01T01:00:00+01:00", "1512086400.000000"),
        ("2017-12-01T00:00:00.000216Z", "1512086400.000216"),
        ("1512085950.000216", "1512085950.000216"),  # the ts of a message
    ],
)
def test_read_messages_since_a_time(project: Any, time: str, oldest: str) -> None:
    slack = project.slack()
    run = project.run(LINE, slack, inputs={"time": time})
    assert run.status == "passed", run.explain()
    assert slack.calls[0][1]["oldest"] == oldest


@pytest.mark.parametrize("time", ["yesterday", "", "1512085950"])
def test_read_messages_refuses_what_is_no_time(project: Any, time: str) -> None:
    slack = project.slack()
    run = project.run(LINE, slack, inputs={"time": time})
    assert run.status == "failed" and "is no time" in run.explain()
    assert slack.calls == []


def test_read_messages_of_a_quiet_channel_runs_no_pass(project: Any) -> None:
    body = (
        LINE + "  RUN the answer to each of them [Answer]\n    AS [answers]\n\n"
        "  SCENARIO OUTLINE: Answer\n"
        "    THEN Hi is posted as a reply to {message}\n\n"
        "    PER [message] IN {read.file}\n"
    )
    slack = project.slack(conversations_history={"ok": True, "messages": []})
    run = project.run(body, slack, inputs={"time": "2017-12-01"})
    assert run.status == "passed", run.explain()
    assert run.outputs("read")["count"] == 0 and len(slack.calls) == 1


def test_read_messages_with_half_a_character_is_kept(project: Any) -> None:
    message = {"type": "message", "text": "Café \ud83d", "ts": "1512085950.000216"}
    slack = project.slack(conversations_history={"ok": True, "messages": [message]})
    run = project.run(LINE, slack, inputs={"time": "2017-12-01"})
    assert run.status == "passed", run.explain()
    assert rows(project, run)[0]["text"] == "Café \ud83d"


def test_read_messages_runs_in_a_dry_run(project: Any) -> None:
    run = project.run(LINE, project.slack(), inputs={"time": "2017-12-01"}, dry_run=True)
    assert run.status == "passed", run.explain()
    assert run.outputs("read")["count"] == 2
