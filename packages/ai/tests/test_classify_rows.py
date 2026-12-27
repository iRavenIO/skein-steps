"""Tests of `classify_rows` (T3.3)."""

from __future__ import annotations

import json
import tracemalloc
from typing import Any

import pytest
from skein.sdk.driver import DriverError
from skein_drivers_model import Model

from skein_steps_ai import row_labels

LINE = (
    "  WHEN each row of data/t.csv is classified by text as one of bug, billing, question "
    "into out.jsonl\n    AS [c]\n"
)
TABLE = "id,text\n1,it crashes\n2,my invoice is wrong\n3,how do I log in\n"


@pytest.fixture(autouse=True)
def no_wait(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(row_labels, "WAIT", 0)


def answer(completion: Any, label: str) -> Any:
    return completion({"label": label, "reason": f"it is {label}"})


def output(run: Any) -> list[dict[str, Any]]:
    assert run.dir is not None
    path = run.dir / run.outputs("c")["output"]["$file"]
    return [json.loads(line) for line in path.read_text().splitlines()]


def test_classify_rows_writes_every_row_with_a_label_and_the_counts(
    project: Any, completion: Any
) -> None:
    project.write("data/t.csv", TABLE)
    model = project.model(
        answer(completion, "bug"), answer(completion, "billing"), answer(completion, "bug")
    )
    run = project.run(LINE, drivers={"model": model})
    assert run.status == "passed", run.explain()
    assert output(run) == [
        {"id": "1", "text": "it crashes", "label": "bug", "reason": "it is bug"},
        {"id": "2", "text": "my invoice is wrong", "label": "billing", "reason": "it is billing"},
        {"id": "3", "text": "how do I log in", "label": "bug", "reason": "it is bug"},
    ]
    outputs = run.outputs("c")
    assert (outputs["rows"], outputs["counts"]) == (3, {"bug": 2, "billing": 1})
    assert [name for name, _ in model.calls] == ["structured"] * 3
    assert "<text>my invoice is wrong</text>" in model.calls[1][1]["prompt"]


def test_classify_rows_a_row_without_the_column_fails_naming_the_row(
    project: Any, completion: Any
) -> None:
    project.write("data/t.csv", "id,body\n1,x\n")
    model = project.model(answer(completion, "bug"))
    run = project.run(LINE, drivers={"model": model})
    assert run.status == "failed" and "row 1 has no column 'text'" in run.explain()
    assert model.calls == []
    assert run.dir is not None and not list(run.dir.rglob("out.jsonl"))


def test_classify_rows_a_retryable_error_on_row_3_is_tried_again_for_that_row(
    project: Any, completion: Any
) -> None:
    project.write("data/t.csv", TABLE)
    model = project.model(
        answer(completion, "bug"),
        answer(completion, "billing"),
        {"$raise": "busy"},
        answer(completion, "question"),
    )
    run = project.run(LINE, drivers={"model": model})
    assert run.status == "passed", run.explain()
    assert [row["label"] for row in output(run)] == ["bug", "billing", "question"]
    assert len(model.calls) == 4
    warnings = [r for r in run.log if r["level"] == "warning" and "tried again" in r["message"]]
    assert [w["fields"]["row"] for w in warnings] == [3]


def test_classify_rows_three_retryable_errors_on_a_row_fail_the_step_and_leave_no_file(
    project: Any, completion: Any
) -> None:
    project.write("data/t.csv", TABLE)
    model = project.model(
        answer(completion, "bug"), answer(completion, "bug"), {"$raise": "busy"}
    )  # the last answer repeats: row 3 fails every time
    run = project.run(LINE, drivers={"model": model})
    assert run.status == "failed"
    assert run.dir is not None and not list(run.dir.rglob("out.jsonl"))
    tries_of_row_3 = [
        row for row in model.calls if "<text>how do I log in</text>" in row[1]["prompt"]
    ]
    assert len(tries_of_row_3) >= 3


def test_classify_rows_a_non_retryable_error_fails_at_once(project: Any) -> None:
    project.write("data/t.csv", TABLE)

    class Refusing(Model):
        calls_made = 0

        def structured(
            self,
            prompt: str,
            schema: dict[str, Any],
            system: str = "",
            name: str = "result",
            max_tokens: int = 0,
            images: list[str] | None = None,
        ) -> Any:
            type(self).calls_made += 1
            raise DriverError("the key is not valid", retryable=False)

    run = project.run(LINE, drivers={"model": Refusing()})
    assert run.status == "failed" and "row 1: the key is not valid" in run.explain()
    assert Refusing.calls_made == 1


def test_classify_rows_a_label_outside_the_list_fails_naming_the_row(
    project: Any, completion: Any
) -> None:
    project.write("data/t.csv", TABLE)
    model = project.unchecked({"label": "bug", "reason": "x"}, {"label": "spam", "reason": "x"})
    run = project.run(LINE, drivers={"model": model})
    assert run.status == "failed"
    assert "row 2: the model answered spam, not one of bug, billing, question" in run.explain()
    assert run.dir is not None and not list(run.dir.rglob("out.jsonl"))  # row 1 was not kept


def test_classify_rows_a_csv_output_and_the_format_follows_the_name(
    project: Any, completion: Any
) -> None:
    project.write("data/t.csv", TABLE)
    model = project.model(answer(completion, "bug"))
    run = project.run(LINE.replace("out.jsonl", "out.csv"), drivers={"model": model})
    assert run.status == "passed", run.explain()
    assert run.dir is not None
    text = (run.dir / run.outputs("c")["output"]["$file"]).read_text()
    assert text.splitlines()[0] == "id,text,label,reason" and len(text.splitlines()) == 4


def test_classify_rows_a_path_for_a_name_fails_the_line(project: Any, completion: Any) -> None:
    project.write("data/t.csv", TABLE)
    model = project.model(answer(completion, "bug"))
    run = project.run(LINE.replace("out.jsonl", "../out.jsonl"), drivers={"model": model})
    assert run.status == "failed" and "not a file name" in run.explain() and model.calls == []


def test_classify_rows_an_empty_file_gives_an_empty_output(project: Any, completion: Any) -> None:
    project.write("data/t.csv", "id,text\n")
    model = project.model(answer(completion, "bug"))
    run = project.run(LINE, drivers={"model": model})
    assert run.status == "passed", run.explain()
    assert run.outputs("c")["rows"] == 0 and run.outputs("c")["counts"] == {} and output(run) == []


def test_classify_rows_1000_rows_keep_memory_flat_and_the_log_reports_every_100(
    project: Any, completion: Any
) -> None:
    path = project.write("data/t.csv", "id,text\n")
    with path.open("a", encoding="utf-8") as out:
        for k in range(1000):
            out.write(f"{k},ticket number {k}\n")
    model = project.model(answer(completion, "bug"))
    tracemalloc.start()
    try:
        run = project.run(LINE, drivers={"model": model})
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert run.status == "passed", run.explain()
    assert run.outputs("c")["rows"] == 1000 and run.outputs("c")["counts"] == {"bug": 1000}
    assert peak < 30 * 1024 * 1024
    reported = [
        r["fields"]["rows"]
        for r in run.log
        if r["message"] == "rows classified" and r["level"] == "info"
    ]
    assert reported == [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1000]


def test_classify_rows_a_second_run_is_cached_and_a_dry_run_is_skipped(
    project: Any, completion: Any
) -> None:
    project.write("data/t.csv", TABLE)
    model = project.model(answer(completion, "bug"))
    first = project.cached(LINE, drivers={"model": model})
    second = project.cached(LINE, drivers={"model": model})
    assert first.status == second.status == "passed" and len(model.calls) == 3
    quiet = project.model()
    dry = project.run(LINE, drivers={"model": quiet}, dry_run=True)
    assert dry.status == "passed" and dry.outputs("c")["rows"] == 0 and quiet.calls == []


def test_classify_rows_the_row_attempts_field_can_be_changed_by_a_subclass(
    project: Any, completion: Any
) -> None:
    project.write("data/t.csv", TABLE)
    project.add_step(
        "from skein_steps_ai.classify_rows import ClassifyRows\n\n\n"
        "class OneTry(ClassifyRows):\n    row_attempts = 1\n"
    )
    model = project.model(answer(completion, "bug"), {"$raise": "busy"})
    run = project.run(LINE, drivers={"model": model})
    assert run.status == "failed"
    # The answers are a sequence that continues across the step's 3 attempts: attempt 1 asks
    # row 1 (bug) and row 2 (busy), attempts 2 and 3 get "busy" at row 1. One try per row, so
    # 2 + 1 + 1 calls (with the default of 3 tries, there would be 4 + 3 + 3).
    assert len(model.calls) == 4
