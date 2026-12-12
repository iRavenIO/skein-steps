"""Tests of `count_rows` (T2.1)."""

from __future__ import annotations

import tracemalloc
from pathlib import Path
from typing import Any

import pytest
from skein import Skein
from skein.testing import fake
from skein_drivers_files import Files

CSV = "id,text\n1,a\n2,é\n3,c\n"


def test_count_rows_and_list_files_on_a_fake_files(project: Any) -> None:
    project.write("data/t.csv", "unused\n")
    files = fake(Files, {"rows": [1, 2, 3, 4], "list": ["a.md", "b.md"]})
    body = (
        "  WHEN the rows of data/t.csv are counted\n    AS [n]\n"
        "  GIVEN the files matching docs/*.md\n    AS [found]\n"
    )
    run = project.run(body, drivers={"files": files})
    assert run.outputs("n") == {"count": 4}
    assert run.outputs("found") == {"paths": ["a.md", "b.md"]}
    assert [name for name, _ in files.calls] == ["rows", "list"]


# ---- in a feature on LocalFiles ------------------------------------------------------------


def test_count_rows_and_list_files_in_a_feature(project: Any) -> None:
    project.write("data/t.csv", CSV)
    for name in ("b.md", "a.md", "sub/c.md"):
        project.write(f"docs/{name}", "x")
    run = project.run(
        "  WHEN the rows of data/t.csv are counted\n    AS [n]\n"
        "  GIVEN the files matching docs/**/*.md\n    AS [found]\n"
    )
    assert run.status == "passed", run.explain()
    assert run.outputs("n") == {"count": 3}
    assert run.outputs("found") == {"paths": ["docs/a.md", "docs/b.md", "docs/sub/c.md"]}


def test_count_rows_keeps_memory_flat(project: Any, tmp_path: Path) -> None:
    path = project.write("data/big.csv", "id,text\n")
    with path.open("a", encoding="utf-8") as out:
        for k in range(200_000):
            out.write(f"{k},some text for row {k}\n")
    tracemalloc.start()
    try:
        run = project.run("  WHEN the rows of data/big.csv are counted\n    AS [n]\n")
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert run.outputs("n") == {"count": 200_000}
    assert peak < 20 * 1024 * 1024, f"peak {peak / 1e6:.0f} MB"


@pytest.mark.parametrize(
    "line",
    [
        "GIVEN the rows read from data/t.csv",
        "GIVEN the document data/t.csv",
        "WHEN the rows of data/t.csv are counted",
        "GIVEN the files matching data/*",
    ],
)
def test_every_step_here_is_safe(project: Any, line: str) -> None:
    project.write("data/t.csv", CSV)
    path = project.root / "features" / "safe.feature"
    path.write_text(f"FEATURE: Safe\n\n  {line}\n")
    plan = Skein(project.root).plan(path)
    assert plan.problems == () and plan.plan is not None
    assert [step.safe for step in plan.plan.lines] == [True]
