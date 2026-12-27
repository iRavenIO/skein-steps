"""Tests of `merge_request_opened`."""

from __future__ import annotations

from typing import Any

import pytest

LINE = "  START when a merge request is opened in my-group/my-project\n    AS [event]\n"
# What GitLab CI sets. The names are those of its reference.
ENV = {
    "CI_PIPELINE_SOURCE": "merge_request_event",
    "CI_PROJECT_PATH": "somebody/fork",
    "CI_MERGE_REQUEST_PROJECT_PATH": "my-group/my-project",
    "CI_MERGE_REQUEST_IID": "12",
    "CI_COMMIT_MESSAGE": "Fix it",
}


def test_a_flow_starts_for_its_event(project: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    run = project.start(monkeypatch, LINE, ENV)
    assert run.status == "passed", run.explain()
    assert run.outputs("event") == {"iid": 12}


@pytest.mark.parametrize(
    "env",
    [
        {**ENV, "CI_PIPELINE_SOURCE": "push"},
        {**ENV, "CI_MERGE_REQUEST_PROJECT_PATH": "my-group/other"},
        {},
    ],
)
def test_a_flow_is_skipped_for_every_other_event(
    project: Any, monkeypatch: pytest.MonkeyPatch, env: dict[str, str]
) -> None:
    run = project.start(monkeypatch, LINE, env)
    assert run.status == "skipped" and run.reason


def test_capitals_in_the_path_make_no_difference(
    project: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    env = {**ENV, "CI_MERGE_REQUEST_PROJECT_PATH": "My-Group/My-Project"}
    assert project.start(monkeypatch, LINE, env).status == "passed"
