"""Tests of `index_files` (T5.1)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from skein import Skein
from skein.testing import fake
from skein_drivers_files import Files

LINE = "  GIVEN an index of the files matching data/many/*.txt\n    AS [files]\n"

PATHS = '''from skein import Result, then


@then("note the path {file}", outputs={"seen": str})
def note_the_path(ctx, file):
    """Give the path back."""
    return Result(0, outputs={"seen": file})
'''

OUTLINE = (
    LINE
    + """  RUN [Each file]
    AS [visited]

  SCENARIO OUTLINE: Each file
    THEN note the path {file}
      AS [noted]
    RETURN {noted.seen}

    PER [file] IN {files.rows}
"""
)


def make_files(project: Any, count: int) -> None:
    for k in range(count):
        project.write(f"data/many/f{k:05d}.txt", "x")
    project.write("data/many/other.csv", "not matched")


def test_index_files_gives_the_rows_of_the_sorted_paths_and_their_count(project: Any) -> None:
    make_files(project, 12)
    run = project.run(LINE)
    assert run.status == "passed", run.explain()
    outputs = run.outputs("files")
    assert outputs["count"] == 12
    assert outputs["rows"]["count"] == 12 and outputs["rows"]["format"] == "text"
    assert run.dir is not None
    listing = run.dir / "steps/0001-files/files/files.txt"
    assert listing.read_text().splitlines() == [f"data/many/f{k:05d}.txt" for k in range(12)]


def test_index_files_on_a_fake_files_calls_list_write_and_index(project: Any) -> None:
    files = fake(
        Files,
        {
            "list": ["a.txt", "b.txt"],
            "write": "x",
            "index": {
                "source": "s", "index": "i", "count": 2, "format": "text", "size": 1,
                "mtime_ns": 1, "sha256": "", "header": [], "snapshot": True,
            },
        },
    )  # fmt: skip
    project.run(LINE, drivers={"files": files})
    names = [name for name, _ in files.calls]
    assert names == ["list", "write", "index"]
    assert files.calls[1][1]["data"] == ["a.txt", "b.txt"]


def test_index_files_an_outline_runs_one_pass_per_file_and_the_context_stays_small(
    project: Any,
) -> None:
    project.add_step(PATHS)
    make_files(project, 5000)
    run = project.run(OUTLINE)
    assert run.status == "passed", run.explain()
    assert run.dir is not None
    visited = run.outputs("visited")
    assert visited["failed"] == 0, [
        line for line in (run.dir / "journal.jsonl").open() if '"failed": true' in line
    ]
    results = visited["results"]
    assert len(results) == 5000
    assert results[0] == "data/many/f00000.txt" and results[-1] == "data/many/f04999.txt"
    assert (
        len(json.dumps(run.outputs("files"))) < 2048
    )  # the paths are in a file, not in the context


def test_index_files_a_pattern_that_matches_nothing_runs_no_pass(project: Any) -> None:
    project.add_step(PATHS)
    run = project.run(OUTLINE)
    assert run.status == "passed", run.explain()
    assert run.outputs("files")["count"] == 0 and run.outputs("visited")["results"] == []


def test_index_files_is_safe_and_a_dry_run_skips_it(project: Any, tmp_path: Path) -> None:
    make_files(project, 3)
    path = project.root / "flows" / "safe.skein"
    path.write_text("FLOW: Safe\n\n" + LINE)
    plan = Skein(project.root).plan(path)
    assert plan.problems == () and plan.plan is not None
    assert [line.safe for line in plan.plan.lines] == [True]
    project.add_step(PATHS)
    dry = project.run(OUTLINE, dry_run=True)
    assert dry.status == "passed", dry.explain()
    assert dry.outputs("files")["count"] == 0 and dry.outputs("visited")["results"] == []
