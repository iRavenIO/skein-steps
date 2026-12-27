"""Tests of `comment_on_merge_request`."""

from __future__ import annotations

from pathlib import Path
from typing import Any

COMMENT = (
    "  THEN {input.text} is posted as a comment on the merge request 1 of my-group/my-project\n"
    "    AS [comment]\n"
)


def test_comment_on_merge_request(project: Any) -> None:
    gitlab = project.gitlab()
    run = project.run(COMMENT, gitlab, inputs={"text": "Looks *good*.\nThank you."})
    assert run.status == "passed", run.explain()
    [(name, sent)] = gitlab.calls
    assert name == "post_projects_merge_requests_notes"
    assert (sent["id"], sent["noteable_id"]) == ("my-group/my-project", 1)
    assert sent["body"] == {"body": "Looks *good*.\nThank you."}
    assert run.outputs("comment") == {"id": 301}


def test_a_comment_without_text_is_refused(project: Any) -> None:
    gitlab = project.gitlab()
    run = project.run(COMMENT, gitlab, inputs={"text": " \n"})
    assert run.status == "failed" and "text" in run.explain()
    assert gitlab.calls == []


def test_two_runs_comment_once_on_each_merge_request(project: Any) -> None:
    readme = (Path(__file__).parent.parent / "README.md").read_text()
    [_, flow] = [part.partition("```")[0] for part in readme.split("```skein\n")[1:]]
    gitlab = project.gitlab()
    for _ in range(2):
        inputs = {"project": "my-group/my-project", "since": "2026-04-01"}
        run = project.run_again(flow.partition("\n\n")[2], gitlab, inputs)
        assert run.status == "passed", run.explain()
    sent = [name for name, _ in gitlab.calls if name.startswith("post_")]
    assert sent == ["post_projects_merge_requests_notes"]
