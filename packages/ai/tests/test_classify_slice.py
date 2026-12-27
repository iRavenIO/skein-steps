"""Tests of `classify_slice` (T5.3). The row loop is shared with `classify_rows`, whose own
tests cover the retries, the log and the memory; these cover a part of a file."""

from __future__ import annotations

import json
from typing import Any

import pytest

from skein_steps_ai import row_labels

FEATURE = """  RUN [Triage part]
    AS [triage]

  SCENARIO OUTLINE: Triage part
    WHEN each row of the part {part} is classified by text as one of bug, billing, question
      AS [classified]
    RETURN {classified.output}

    PER [part] IN {input.tickets}
      IN BATCHES OF 50
      STOP ON FAILURE
"""


@pytest.fixture(autouse=True)
def no_wait(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(row_labels, "WAIT", 0)


def table(project: Any, rows: int) -> None:
    project.write(
        "data/t.csv", "id,text\n" + "".join(f"{k},ticket number {k}\n" for k in range(rows))
    )


def labels(run: Any) -> list[dict[str, Any]]:
    assert run.dir is not None
    found: list[dict[str, Any]] = []
    for item in run.outputs("triage")["results"]:
        text = (run.dir / item["$file"]).read_text(encoding="utf-8")
        found += [json.loads(line) for line in text.splitlines()]
    return found


def test_classify_slice_four_passes_over_200_rows_classify_every_row_once(
    project: Any, completion: Any
) -> None:
    table(project, 200)
    model = project.model(completion({"label": "billing", "reason": "x"}))
    run = project.run(FEATURE, drivers={"model": model}, inputs={"tickets": "data/t.csv"})
    assert run.status == "passed", run.explain()
    results = run.outputs("triage")["results"]
    assert len(results) == 4 and all(item["root"] == "run" for item in results)
    rows = labels(run)
    assert [row["id"] for row in rows] == [str(k) for k in range(200)]  # in order, once each
    assert {row["label"] for row in rows} == {"billing"} and len(model.calls) == 200


def test_classify_slice_the_output_name_has_the_start_and_the_counts_are_the_parts(
    project: Any, completion: Any
) -> None:
    table(project, 120)
    model = project.model(completion({"label": "bug", "reason": "x"}))
    run = project.run(FEATURE, drivers={"model": model}, inputs={"tickets": "data/t.csv"})
    assert run.status == "passed", run.explain()
    names = sorted(item["$file"].rsplit("/", 1)[1] for item in run.outputs("triage")["results"])
    assert names == ["part-0.jsonl", "part-100.jsonl", "part-50.jsonl"]
    assert run.dir is not None
    counts = [
        json.loads(p.read_text())["outputs"]
        for p in sorted(run.dir.glob("steps/*-classified/attempt-1/result.json"))
    ]
    assert [(c["rows"], c["counts"]) for c in counts] == [
        (50, {"bug": 50}),
        (50, {"bug": 50}),
        (20, {"bug": 20}),
    ]


def test_classify_slice_a_failure_names_the_row_of_the_file(project: Any, completion: Any) -> None:
    table(project, 100)
    answers = [{"label": "bug", "reason": "x"}] * 60 + [{"label": "spam", "reason": "x"}]
    model = project.unchecked(*answers)
    run = project.run(FEATURE, drivers={"model": model}, inputs={"tickets": "data/t.csv"})
    assert run.status == "failed"
    assert "row 61: the model answered spam" in run.explain()  # the 61st row of the file
    model = project.model(*(completion(answer) for answer in answers))  # the fake refuses it
    run = project.run(FEATURE, drivers={"model": model}, inputs={"tickets": "data/t.csv"})
    assert run.status == "failed" and "row 61: " in run.explain() and "'spam'" in run.explain()


def test_classify_slice_a_second_run_is_cached_and_a_dry_run_runs_nothing(
    project: Any, completion: Any
) -> None:
    table(project, 100)
    model = project.model(completion({"label": "bug", "reason": "x"}))
    inputs = {"tickets": "data/t.csv"}
    first = project.cached(FEATURE, drivers={"model": model}, inputs=inputs)
    again = project.cached(FEATURE, drivers={"model": model}, inputs=inputs)
    assert first.status == again.status == "passed" and len(model.calls) == 100
    quiet = project.model()
    dry = project.run(FEATURE, drivers={"model": quiet}, inputs=inputs, dry_run=True)
    assert dry.status == "passed", dry.explain()
    assert quiet.calls == []
