"""Which steps of the package are safe to repeat, and which a dry run runs."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

SAFE = {
    "comment_on_issue": False,
    "move_issue": False,
    "open_issue": False,
    "open_issue_as": False,
    "read_comments": True,
    "read_issue": True,
    "search_issues": True,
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
