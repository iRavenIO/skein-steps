"""Tests of `pipeline_failed`."""

from __future__ import annotations

from typing import Any

import pytest

LINE = "  START when a pipeline fails in my-group/my-project\n    AS [event]\n"
# What GitLab CI sets. The names are those of its reference.
ENV = {
    "CI_PIPELINE_SOURCE": "push",
    "CI_PROJECT_PATH": "my-group/my-project",
    "CI_PIPELINE_ID": "77",
    "CI_PIPELINE_URL": "https://gitlab.example.com/my-group/my-project/-/pipelines/77",
    "SKEIN_PIPELINE_STATUS": "failed",
}


def test_a_flow_starts_for_its_event(project: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    run = project.start(monkeypatch, LINE, ENV)
    assert run.status == "passed", run.explain()
    assert run.outputs("event") == {"id": 77, "url": ENV["CI_PIPELINE_URL"]}


@pytest.mark.parametrize(
    "env",
    [
        {**ENV, "SKEIN_PIPELINE_STATUS": "success"},
        {**ENV, "CI_PROJECT_PATH": "my-group/other"},
        {},
    ],
)
def test_a_flow_is_skipped_for_every_other_event(
    project: Any, monkeypatch: pytest.MonkeyPatch, env: dict[str, str]
) -> None:
    run = project.start(monkeypatch, LINE, env)
    assert run.status == "skipped" and run.reason
