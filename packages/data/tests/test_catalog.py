"""The catalog of the data package equals its snapshot (T2.3, kept up to date by every step)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

# Of the package, and `every`, `every_day`, `pick`, `the_line_is_done_again` and
# `the_line_is_skipped`, which the core brings.
STEPS = (
    "every",
    "every_day",
    "combine_hashes",
    "count_rows",
    "evaluate",
    "hash_chunk",
    "index_files",
    "join_files",
    "list_files",
    "pick",
    "read_document",
    "read_rows",
    "write_rows",
    "the_line_is_done_again",
    "the_line_is_skipped",
)


def test_the_catalog_lists_every_step_of_the_package_with_its_example(
    project: Any, tmp_path: Path
) -> None:
    expected = Path(__file__).parent / "catalog.md"
    done = subprocess.run(
        [str(Path(sys.executable).parent / "skein"), "catalog", "--format", "md"],
        cwd=project.root,
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    names = [line[4:] for line in done.stdout.splitlines() if line.startswith("### ")]
    assert names == list(STEPS)
    assert done.stdout == expected.read_text(encoding="utf-8"), "update tests/catalog.md"
