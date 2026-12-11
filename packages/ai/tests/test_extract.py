"""Tests of `extract` (T3.1)."""

from __future__ import annotations

from typing import Any

from skein_drivers_model.schema import check_schema

from skein_steps_ai import extract as module

LINE = "  WHEN name, date are extracted from {input.text}\n    AS [e]\n"
INPUTS = {"text": "Mail from Kim on 3 May."}


def test_extract_gives_one_value_per_field(project: Any, completion: Any) -> None:
    model = project.model(completion({"name": "Kim", "date": "3 May", "extra": "ignored"}))
    run = project.run(LINE, drivers={"model": model}, inputs=INPUTS)
    assert run.status == "passed", run.explain()
    assert run.outputs("e") == {"data": {"name": "Kim", "date": "3 May"}}


def test_extract_a_field_the_model_left_out_is_empty(project: Any, completion: Any) -> None:
    model = project.model(completion({"name": "Kim"}))
    run = project.run(LINE, drivers={"model": model}, inputs=INPUTS)
    assert run.outputs("e") == {"data": {"name": "Kim", "date": ""}}


def test_extract_sends_an_object_with_one_required_text_property_per_field(
    project: Any, completion: Any
) -> None:
    model = project.model(completion({"name": "Kim", "date": "x"}))
    project.run(LINE, drivers={"model": model}, inputs=INPUTS)
    [(_, sent)] = model.calls
    check_schema(sent["schema"])
    assert sent["schema"] == module.schema(["name", "date"])
    assert sent["schema"]["required"] == ["name", "date"]
    assert sent["schema"]["properties"] == {"name": {"type": "string"}, "date": {"type": "string"}}
    assert "<text>Mail from Kim on 3 May.</text>" in sent["prompt"]
    assert sent["system"] == module.SYSTEM


def test_extract_bad_fields_fail_the_line_and_a_second_run_is_cached(
    project: Any, completion: Any
) -> None:
    model = project.model(completion({"name": "Kim", "date": "x"}))
    bad = project.run(
        "  WHEN a, a are extracted from {input.text}\n    AS [e]\n",
        drivers={"model": model},
        inputs=INPUTS,
    )
    assert bad.status == "failed" and model.calls == []
    project.cached(LINE, drivers={"model": model}, inputs=INPUTS)
    project.cached(LINE, drivers={"model": model}, inputs=INPUTS)
    assert len(model.calls) == 1


def test_extract_a_dry_run_skips_it(project: Any) -> None:
    model = project.model()
    run = project.run(LINE, drivers={"model": model}, inputs=INPUTS, dry_run=True)
    assert run.outputs("e") == {"data": {}} and model.calls == []
