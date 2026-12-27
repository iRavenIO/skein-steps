"""Tests of `write_rows`."""

from __future__ import annotations

import json
from typing import Any

import pytest

TABLE = 'id,text\n1,a\n2,é\n3,"c, d"\n'
ROWS = [{"id": "1", "text": "a"}, {"id": "2", "text": "é"}, {"id": "3", "text": "c, d"}]

PARTS = '''from skein import File, Result, then


@then("make the part {n}", outputs={"file": File})
def make_part(ctx, n):
    """Write two rows into a file; part 2 fails."""
    if n == "2":
        return Result.fail("part 2 is bad")
    path = ctx.workdir / f"part-{n}.jsonl"
    path.write_text("".join(f'{{"n": {n}, "k": {k}}}\\n' for k in range(2)), encoding="utf-8")
    return Result(0, outputs={"file": File(path)})
'''

OUTLINE = """  RUN [Make part]
    AS [parts]
  THEN {parts.results} are written to all.jsonl
    AS [w]

  SCENARIO OUTLINE: Make part
    THEN make the part {n}
      AS [p]
    RETURN {p.file}

    PER [n] IN {input.numbers}
"""


@pytest.mark.parametrize("extension", ["csv", "tsv", "json", "jsonl", "yaml"])
def test_write_rows_in_every_format_by_extension_and_read_back(
    project: Any, extension: str
) -> None:
    project.write("data/t.csv", TABLE)
    run = project.run(
        "  GIVEN the rows read from data/t.csv\n    AS [r]\n"
        f"  THEN {{r.rows}} are written to out.{extension}\n    AS [w]\n"
        "  GIVEN the rows read from {w.file}\n    AS [back]\n"
    )
    assert run.status == "passed", run.explain()
    assert run.outputs("w")["count"] == 3
    assert run.outputs("back")["rows"] == ROWS  # strings in, strings out, in every format


def test_write_rows_of_text_lines(project: Any) -> None:
    project.write("data/t.txt", "alpha\nbeta\n")
    run = project.run(
        "  GIVEN the rows read from data/t.txt\n    AS [r]\n"
        "  THEN {r.rows} are written to out.md\n    AS [w]\n"
    )
    assert run.status == "passed", run.explain()
    assert run.dir is not None
    assert (run.dir / run.outputs("w")["file"]["$file"]).read_text() == "alpha\nbeta\n"
    assert run.outputs("w")["count"] == 2


def test_write_rows_writes_the_rows_of_files_in_order_and_skips_a_failed_pass(
    project: Any,
) -> None:
    project.add_step(PARTS)
    run = project.run(OUTLINE, inputs={"numbers": [1, 2, 3]})
    assert run.status == "passed", run.explain()
    assert run.outputs("parts")["failed"] == 1
    written = run.outputs("w")
    assert written["count"] == 4
    assert run.dir is not None
    path = run.dir / written["file"]["$file"]
    assert [json.loads(line) for line in path.read_text().splitlines()] == [
        {"n": 1, "k": 0},
        {"n": 1, "k": 1},
        {"n": 3, "k": 0},
        {"n": 3, "k": 1},
    ]
    warnings = [r for r in run.log if r["level"] == "warning"]
    assert [w["fields"]["skipped"] for w in warnings if "skipped" in w["message"]] == [1]


def test_write_rows_a_second_run_writes_the_same_bytes(project: Any) -> None:
    project.write("data/t.csv", TABLE)
    body = (
        "  GIVEN the rows read from data/t.csv\n    AS [r]\n"
        "  THEN {r.rows} are written to out.jsonl\n    AS [w]\n"
    )
    first, second = project.run(body), project.run(body)
    assert first.dir is not None and second.dir is not None
    a = (first.dir / first.outputs("w")["file"]["$file"]).read_bytes()
    b = (second.dir / second.outputs("w")["file"]["$file"]).read_bytes()
    assert a == b and a.count(b"\n") == 3


def test_write_rows_refuses_a_path_for_a_name_and_nothing_else_is_written(project: Any) -> None:
    project.write("data/t.csv", TABLE)
    run = project.run(
        "  GIVEN the rows read from data/t.csv\n    AS [r]\n"
        "  THEN {r.rows} are written to ../escape.jsonl\n    AS [w]\n"
    )
    assert run.status == "failed" and "not a file name" in run.explain()
    assert not (project.root.parent / "escape.jsonl").exists()


def test_write_rows_data_that_does_not_fit_the_format_fails_without_retry(project: Any) -> None:
    project.write("data/t.csv", TABLE)
    run = project.run(
        "  GIVEN the rows read from data/t.csv\n    AS [r]\n"
        "  THEN {r.rows} are written to out.txt\n    AS [w]\n"  # text takes lines, not dicts
    )
    assert run.status == "failed" and "text takes" in run.explain()
    assert run.dir is not None
    assert len(list(run.dir.glob("steps/*-w/attempt-*"))) == 1


def test_write_rows_a_dry_run_skips_the_write_and_commits_the_dry_outputs(project: Any) -> None:
    project.write("data/t.csv", TABLE)
    run = project.run(
        "  GIVEN the rows read from data/t.csv\n    AS [r]\n"
        "  THEN {r.rows} are written to out.jsonl\n    AS [w]\n",
        dry_run=True,
    )
    assert run.status == "passed", run.explain()
    assert run.outputs("w")["count"] == 0
    assert run.dir is not None and not list(run.dir.glob("steps/*-w/files/*"))
