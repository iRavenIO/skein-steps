"""Tests of `read_rows` (T2.1)."""

from __future__ import annotations

from typing import Any

import pytest
from skein import Skein
from skein.testing import fake
from skein_drivers_files import Files

CSV = "id,text\n1,a\n2,é\n3,c\n"


def test_read_rows_on_a_fake_files(project: Any) -> None:
    project.write("data/t.csv", "unused: the fake answers\n")  # a file parameter must exist
    files = fake(Files, {"rows": [{"id": "1"}, {"id": "2"}]})
    run = project.run(
        "  GIVEN the rows read from data/t.csv\n    AS [r]\n", drivers={"files": files}
    )
    assert run.status == "passed", run.explain()
    assert run.outputs("r")["rows"] == [{"id": "1"}, {"id": "2"}]
    [(name, arguments)] = files.calls
    assert name == "rows" and arguments["path"].endswith("data/t.csv")


def test_read_rows_in_a_feature(project: Any) -> None:
    project.write("data/t.csv", CSV)
    run = project.run("  GIVEN the rows read from data/t.csv\n    AS [r]\n")
    assert run.status == "passed", run.explain()
    assert run.outputs("r")["rows"] == [
        {"id": "1", "text": "a"},
        {"id": "2", "text": "é"},
        {"id": "3", "text": "c"},
    ]


def test_read_rows_of_json_jsonl_and_yaml(project: Any) -> None:
    project.write("data/a.jsonl", '{"k": 1}\n{"k": 2}\n')
    project.write("data/b.json", '[{"k": 3}]')
    project.write("data/c.yaml", "- k: 4\n")
    body = "".join(
        f"  GIVEN the rows read from data/{name}\n    AS [{key}]\n"
        for name, key in (("a.jsonl", "a"), ("b.json", "b"), ("c.yaml", "c"))
    )
    run = project.run(body)
    assert run.status == "passed", run.explain()
    assert [run.outputs(k)["rows"] for k in "abc"] == [[{"k": 1}, {"k": 2}], [{"k": 3}], [{"k": 4}]]


def test_read_rows_over_the_output_limit_fails_the_line_with_the_cores_reason(
    project: Any,
) -> None:
    project.write(
        "data/big.jsonl", "".join('{"text": "%s"}\n' % ("x" * 100) for _ in range(12_000))
    )
    assert (project.root / "data/big.jsonl").stat().st_size > 1_048_576
    run = project.run("  GIVEN the rows read from data/big.jsonl\n    AS [r]\n")
    assert run.status == "failed"
    assert "max_output_bytes" in run.explain() and "return a File for large data" in run.explain()


def test_a_missing_file_fails_the_line_and_is_not_retried(project: Any) -> None:
    run = project.run("  GIVEN the rows read from data/missing.csv\n    AS [r]\n")
    assert run.status == "failed"
    assert run.dir is not None and len(list(run.dir.glob("steps/*/attempt-*"))) == 1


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
