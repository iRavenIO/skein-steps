"""The start steps of `github` and `gitlab` and the trigger writers of their drivers agree."""

from __future__ import annotations

from pathlib import Path

import pytest
from skein import Skein

SKEIN_TOML = """[skein]
flows = "flows/"

[use]
steps = ["skein-steps-{service}"]

[drivers.{service}]
use = "skein_drivers_{service}:{driver}"
"""
FLOW = """FLOW: Tell what happened

  START {start}

  GIVEN {read}
    AS [read]
"""
GITHUB = ("github", "GitHubApi", "github-actions", "the open pull requests of octo/hello")
GITLAB = ("gitlab", "GitLabApi", "gitlab-ci", "the open merge requests of my-group/my-project")


@pytest.mark.parametrize(
    ("service", "start", "event"),
    [
        (GITHUB, "when a pull request is opened in octo/hello", "types: [opened]"),
        (GITHUB, "when a pull request is merged in octo/hello", "pull_request.merged == true"),
        (GITHUB, "when a workflow run fails in octo/hello", "workflow_run:"),
        (
            GITLAB,
            "when a merge request is opened in my-group/my-project",
            '$CI_PIPELINE_SOURCE == "merge_request_event"',
        ),
        (GITLAB, "when a merge request is merged in my-group/my-project", "$CI_COMMIT_MESSAGE"),
        (GITLAB, "when a pipeline fails in my-group/my-project", "when: on_failure"),
    ],
)
def test_the_writer_of_the_service_starts_the_flow(
    tmp_path: Path, service: tuple[str, str, str, str], start: str, event: str
) -> None:
    name, driver, writer, read = service
    (tmp_path / "flows").mkdir()
    (tmp_path / "skein.toml").write_text(SKEIN_TOML.format(service=name, driver=driver))
    (tmp_path / "flows" / "tell.skein").write_text(FLOW.format(start=start, read=read))
    files = Skein(tmp_path).triggers([writer])
    assert not files.problems
    [text] = files.values()
    assert "skein run flows/tell.skein" in text and event in text
    # the person who installs the file reads there which secret to set
    assert f"SKEIN_DRIVERS__{name.upper()}__TOKEN" in text
