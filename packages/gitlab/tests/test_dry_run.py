"""The steps that only read also run in a dry run."""

from __future__ import annotations

from typing import Any

import pytest

DIFF = "  GIVEN the diff of the merge request 1 of my-group/my-project\n    AS [diff]\n"
PIPELINE = "  GIVEN the pipeline of the merge request 1 of my-group/my-project\n    AS [pipeline]\n"
OPEN = "  GIVEN the open merge requests of my-group/my-project\n    AS [open]\n"


@pytest.mark.parametrize("line", [DIFF, PIPELINE, OPEN])
def test_a_step_that_reads_runs_in_a_dry_run(project: Any, line: str) -> None:
    gitlab = project.gitlab()
    run = project.run(line, gitlab, dry_run=True)
    assert run.status == "passed", run.explain()
    assert len(gitlab.calls) == 1
