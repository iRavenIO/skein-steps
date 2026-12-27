"""Tests of `pull_request_opened`."""

from __future__ import annotations

from typing import Any

import pytest

LINE = "  START when a pull request is opened in octo/hello\n    AS [event]\n"
NAME = "pull_request"
EVENT = {
    "action": "opened",
    "number": 12,
    "pull_request": {"number": 12, "merged": False},
    "repository": {"full_name": "Octo/Hello"},  # capitals make no difference
}


def event(**changes: Any) -> dict[str, Any]:
    return {**EVENT, **changes}


@pytest.mark.parametrize("name", ["pull_request", "pull_request_target"])
def test_a_flow_starts_for_its_event(
    project: Any, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    run = project.start(monkeypatch, LINE, name, EVENT)
    assert run.status == "passed", run.explain()
    assert run.outputs("event") == {"number": 12}


@pytest.mark.parametrize(
    ("name", "found"),
    [
        ("push", {"ref": "refs/heads/main"}),
        (NAME, event(action="synchronize")),
        (NAME, event(action="closed")),
        ("issues", event()),
        (NAME, event(repository={"full_name": "octo/other"})),
    ],
)
def test_a_flow_is_skipped_for_every_other_event(
    project: Any, monkeypatch: pytest.MonkeyPatch, name: str, found: dict[str, Any]
) -> None:
    run = project.start(monkeypatch, LINE, name, found)
    assert run.status == "skipped" and run.reason


def test_without_an_event_the_flow_is_skipped(project: Any) -> None:
    run = project.run(LINE + "  GIVEN the open pull requests of octo/hello\n", project.github())
    assert run.status == "skipped" and run.reason


def test_an_event_that_cannot_be_read_fails(project: Any) -> None:
    line = LINE + "  GIVEN the open pull requests of octo/hello\n"
    inputs = {"event": NAME, "event_path": str(project.root / "none.json")}
    run = project.run(line, project.github(), inputs=inputs)
    assert run.status == "failed" and "none.json" in run.explain()
