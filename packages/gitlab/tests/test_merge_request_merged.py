"""Tests of `merge_request_merged`."""

from __future__ import annotations

from typing import Any

import pytest

LINE = "  START when a merge request is merged in my-group/my-project\n    AS [event]\n"
MESSAGE = (
    "Merge branch 'fix-1' into 'main'\n\nFix it\n\nCloses #4\n\n"
    "See merge request my-group/my-project!12"
)
# What GitLab CI sets. The names are those of its reference.
ENV = {
    "CI_PIPELINE_SOURCE": "push",
    "CI_PROJECT_PATH": "my-group/my-project",
    "CI_COMMIT_BRANCH": "main",
    "CI_COMMIT_MESSAGE": MESSAGE,
}


def test_a_flow_starts_for_its_event(project: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    run = project.start(monkeypatch, LINE, ENV)
    assert run.status == "passed", run.explain()
    assert run.outputs("event") == {"iid": 12}


@pytest.mark.parametrize(
    "env",
    [
        {**ENV, "CI_PIPELINE_SOURCE": "schedule"},
        {**ENV, "CI_PROJECT_PATH": "my-group/other"},
        {**ENV, "CI_COMMIT_MESSAGE": "Fix it"},
        {**ENV, "CI_COMMIT_BRANCH": "fix-2"},  # a new branch that starts at the merge
        {**ENV, "CI_COMMIT_MESSAGE": MESSAGE.replace("!12", "-2!12")},  # of another project
        {},
    ],
)
def test_a_flow_is_skipped_for_every_other_event(
    project: Any, monkeypatch: pytest.MonkeyPatch, env: dict[str, str]
) -> None:
    run = project.start(monkeypatch, LINE, env)
    assert run.status == "skipped" and run.reason
