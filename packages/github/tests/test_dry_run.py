"""The steps that only read also run in a dry run."""

from __future__ import annotations

from typing import Any

import pytest

DIFF = "  GIVEN the diff of the pull request 1 of octo/hello\n    AS [diff]\n"
CHECKS = "  GIVEN the checks of the pull request 1 of octo/hello\n    AS [checks]\n"
OPEN = "  GIVEN the open pull requests of octo/hello\n    AS [open]\n"


@pytest.mark.parametrize("line", [DIFF, CHECKS, OPEN])
def test_a_step_that_reads_runs_in_a_dry_run(project: Any, line: str) -> None:
    github = project.github()
    run = project.run(line, github, dry_run=True)
    assert run.status == "passed", run.explain()
    assert github.calls  # it did ask
