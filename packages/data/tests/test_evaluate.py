"""Tests of `evaluate` (T2.3)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

LABELS = "id,label,note\n1,bug,x\n2,billing,y\n3,question,z\n4,bug,w\n"
BODY = "  THEN {{o.file}} is compared with data/labels.csv by id\n    AS [score]\n"


def feature(output_name: str = "out.csv") -> str:
    return (
        f"  GIVEN the rows read from data/{output_name}\n    AS [raw]\n"
        f"  THEN {{raw.rows}} are written to {output_name}\n    AS [o]\n"
        "  THEN {o.file} is compared with data/labels.csv by id\n    AS [score]\n"
    )


def direct(output_name: str) -> str:
    return f"  THEN data/{output_name} is compared with data/labels.csv by id\n    AS [score]\n"


def report(run: Any) -> list[dict[str, Any]]:
    assert run.dir is not None
    path = run.dir / run.outputs("score")["report"]["$file"]
    return [json.loads(line) for line in path.read_text().splitlines()]


def test_evaluate_all_equal(project: Any) -> None:
    project.write("data/labels.csv", LABELS)
    project.write("data/out.csv", "id,label,note\n1,bug,x\n2,billing,y\n3,question,z\n4,bug,w\n")
    run = project.run(direct("out.csv"))
    assert run.status == "passed", run.explain()
    assert run.outputs("score")["accuracy"] == {"label": 1.0, "note": 1.0}
    assert run.outputs("score")["rows"] == 4 and run.outputs("score")["missing"] == 0
    assert report(run) == []


def test_evaluate_one_difference_in_one_column(project: Any) -> None:
    project.write("data/labels.csv", LABELS)
    project.write("data/out.csv", "id,label,note\n1,bug,x\n2,Billing ,y\n3,bug,z\n4,bug,w\n")
    run = project.run(direct("out.csv"))
    score = run.outputs("score")
    assert score["accuracy"] == {"label": 0.75, "note": 1.0}  # "Billing " equals billing
    assert report(run) == [{"key": "3", "column": "label", "expected": "question", "got": "bug"}]


def test_evaluate_a_key_missing_from_the_output_and_an_extra_one(project: Any) -> None:
    project.write("data/labels.csv", LABELS)
    project.write("data/out.csv", "id,label\n1,bug\n2,billing\n9,bug\n")
    run = project.run(direct("out.csv"))
    score = run.outputs("score")
    assert (score["rows"], score["missing"]) == (2, 2)
    assert score["accuracy"] == {"label": 1.0}  # `note` is not in the output: not compared
    assert report(run) == [{"key": "3", "missing": True}, {"key": "4", "missing": True}]


def test_evaluate_a_key_twice_in_either_file_fails_naming_the_key_and_the_file(
    project: Any,
) -> None:
    project.write("data/labels.csv", LABELS)
    project.write("data/dup.csv", "id,label\n1,bug\n1,bug\n")
    run = project.run(direct("dup.csv"))
    assert run.status == "failed"
    assert "'1' is twice in dup.csv" in run.explain()
    project.write("data/twice.csv", "id,label\n1,bug\n1,billing\n")
    project.write("data/out.csv", "id,label\n1,bug\n")
    run = project.run("  THEN data/out.csv is compared with data/twice.csv by id\n    AS [score]\n")
    assert run.status == "failed" and "is twice in twice.csv" in run.explain()
    assert run.dir is not None and len(list(run.dir.glob("steps/*-score/attempt-*"))) == 1


def test_evaluate_a_row_without_the_key_fails_naming_the_row(project: Any) -> None:
    project.write("data/labels.csv", LABELS)
    project.write("data/out.csv", "ident,label\n1,bug\n")
    run = project.run(direct("out.csv"))
    assert run.status == "failed" and "row 1 of out.csv has no column 'id'" in run.explain()


def test_evaluate_csv_against_jsonl(project: Any) -> None:
    project.write("data/labels.csv", LABELS)
    project.write(
        "data/out.jsonl",
        '{"id": "1", "label": "BUG"}\n{"id": 2, "label": "billing"}\n{"id": "3", "label": "x"}\n',
    )
    run = project.run(direct("out.jsonl"))
    assert run.status == "passed", run.explain()
    assert run.outputs("score")["accuracy"] == {"label": 0.6667}
    assert report(run)[0] == {"key": "3", "column": "label", "expected": "question", "got": "x"}
    assert report(run)[1] == {"key": "4", "missing": True}


def test_evaluate_nothing_matched_gives_empty_accuracy(project: Any) -> None:
    project.write("data/labels.csv", LABELS)
    project.write("data/out.csv", "id,label\n7,bug\n")
    run = project.run(direct("out.csv"))
    assert run.outputs("score")["accuracy"] == {} and run.outputs("score")["missing"] == 4


def test_evaluate_a_dry_run_skips_it(project: Any) -> None:
    project.write("data/labels.csv", LABELS)
    project.write("data/out.csv", "id,label\n1,bug\n")
    run = project.run(direct("out.csv"), dry_run=True)
    assert run.status == "passed", run.explain()
    assert run.outputs("score")["rows"] == 0 and run.outputs("score")["accuracy"] == {}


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
    assert names == sorted(names) and "evaluate" in names and len(names) >= 6
    for step in (
        "read_rows",
        "read_document",
        "count_rows",
        "list_files",
        "write_rows",
        "evaluate",
    ):
        assert f"### {step}" in done.stdout
    assert done.stdout == expected.read_text(encoding="utf-8"), "update tests/catalog.md"
