"""Tests of `workflow_run_failed`."""

from __future__ import annotations

from typing import Any

import pytest

LINE = "  START when a workflow run fails in octo/hello\n    AS [event]\n"
NAME = "workflow_run"
FAILED = {
    "id": 77,
    "name": "tests",
    "conclusion": "failure",
    "html_url": "https://github.com/octo/hello/actions/runs/77",
}
EVENT = {
    "action": "completed",
    "workflow_run": FAILED,
    "repository": {"full_name": "octo/hello"},
}


def event(**changes: Any) -> dict[str, Any]:
    return {**EVENT, **changes}


@pytest.mark.parametrize("name", ["workflow_run"])
def test_a_flow_starts_for_its_event(
    project: Any, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    run = project.start(monkeypatch, LINE, name, EVENT)
    assert run.status == "passed", run.explain()
    assert run.outputs("event") == {"id": 77, "name": "tests", "url": FAILED["html_url"]}


@pytest.mark.parametrize(
    ("name", "found"),
    [
        ("push", {"ref": "refs/heads/main"}),
        (NAME, event(action="requested")),
        (NAME, event(workflow_run={**FAILED, "conclusion": "success"})),
        (NAME, event(workflow_run={**FAILED, "conclusion": "cancelled"})),
        (NAME, event(repository={"full_name": "octo/other"})),
    ],
)
def test_a_flow_is_skipped_for_every_other_event(
    project: Any, monkeypatch: pytest.MonkeyPatch, name: str, found: dict[str, Any]
) -> None:
    run = project.start(monkeypatch, LINE, name, found)
    assert run.status == "skipped" and run.reason


@pytest.mark.parametrize("conclusion", ["timed_out", "startup_failure"])
def test_a_run_that_could_not_finish_has_failed(
    project: Any, monkeypatch: pytest.MonkeyPatch, conclusion: str
) -> None:
    found = event(workflow_run={**FAILED, "conclusion": conclusion})
    assert project.start(monkeypatch, LINE, NAME, found).status == "passed"
