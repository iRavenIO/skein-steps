"""Tests of `upload_file`."""

from __future__ import annotations

from pathlib import Path
from typing import Any

LINE = "  THEN the file out/notes.txt is uploaded to the channel C123ABC456\n    AS [shown]\n"


def with_file(project: Any) -> None:
    (project.root / "out").mkdir()
    (project.root / "out" / "notes.txt").write_text("Buy bread.")


def test_upload_file(project: Any) -> None:
    with_file(project)
    slack = project.slack()
    run = project.run(LINE, slack)
    assert run.status == "passed", run.explain()
    [(name, sent)] = slack.calls
    assert name == "files_upload" and sent["channel"] == "C123ABC456"
    assert Path(sent["file"]).name == "notes.txt"
    assert Path(project.root, sent["file"]).read_text() == "Buy bread."
    assert run.outputs("shown") == {"id": "F123ABC456"}


def test_upload_file_of_an_earlier_line(project: Any) -> None:
    body = (
        "  GIVEN the messages of the channel C123ABC456 since 2017-12-01\n    AS [read]\n"
        "  THEN the file {read.file} is uploaded to the channel C999\n"
    )
    slack = project.slack()
    run = project.run(body, slack)
    assert run.status == "passed", run.explain()
    sent = slack.calls[-1][1]
    assert sent["channel"] == "C999"
    assert Path(project.root, sent["file"]).read_bytes() == project.content(run, "read")


def test_upload_file_that_is_not_there_is_refused(project: Any) -> None:
    slack = project.slack()
    assert project.run(LINE, slack).status != "passed"
    assert slack.calls == []


def test_upload_file_that_fails_is_not_made_again(project: Any) -> None:
    with_file(project)
    slack = project.slack(files_upload={"$raise": "the connection broke"})
    run = project.run(LINE, slack)
    assert run.status == "failed" and "the connection broke" in run.explain()
    assert len(slack.calls) == 1


def test_upload_file_a_dry_run_sends_nothing(project: Any) -> None:
    with_file(project)
    slack = project.slack()
    run = project.run(LINE, slack, dry_run=True)
    assert run.status == "passed", run.explain()
    assert slack.calls == [] and run.outputs("shown") == {"id": "dry-run"}
