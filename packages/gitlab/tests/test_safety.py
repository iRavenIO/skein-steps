"""Which steps of the package are safe to repeat, and which a dry run runs."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

SAFE = {
    "comment_on_merge_request": False,
    "list_merged_merge_requests": True,
    "list_open_merge_requests": True,
    "merge_request_merged": True,
    "merge_request_opened": True,
    "open_gitlab_issue": False,
    "open_merge_request": False,
    "open_merge_request_into": False,
    "pipeline_failed": True,
    "read_gitlab_file": True,
    "read_merge_request": True,
    "read_merge_request_diff": True,
    "read_merge_request_pipeline": True,
    "search_gitlab_issues": True,
}


def test_each_step_and_whether_it_is_safe(project: Any) -> None:
    done = subprocess.run(
        [str(Path(sys.executable).parent / "skein"), "catalog", "--format", "md"],
        cwd=project.root,
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    found: dict[str, bool] = {}
    for part in done.stdout.split("\n### ")[1:]:
        found[part.partition("\n")[0]] = "\n- Safe: yes" in part
    core = ("every", "every_day", "pick", "the_line_is_done_again", "the_line_is_skipped")
    for name in core:  # the core brings them
        assert found.pop(name)
    assert found == SAFE
