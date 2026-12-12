"""Tests of `read_image` (T8.3)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from skein_steps_ai import read_image as module
from skein_steps_ai.prompts import fields_schema

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16
LINE = "  WHEN total, date are read from the image data/receipt.png\n    AS [r]\n"


def test_read_image_gives_the_fields(project: Any, completion: Any) -> None:
    project.write("data/receipt.png", PNG)
    model = project.model(completion({"total": "12.50", "date": "2026-12-01"}))
    run = project.run(LINE, drivers={"model": model})
    assert run.status == "passed", run.explain()
    assert run.outputs("r") == {"data": {"total": "12.50", "date": "2026-12-01"}}
    [(name, sent)] = model.calls
    assert name == "structured" and [Path(p).name for p in sent["images"]] == ["receipt.png"]
    assert sent["schema"] == fields_schema(["total", "date"])
    assert "<fields>total, date</fields>" in sent["prompt"]
    assert sent["system"] == module.SYSTEM


def test_read_image_a_missing_field_is_empty(project: Any, completion: Any) -> None:
    project.write("data/receipt.png", PNG)
    model = project.model(completion({"total": "12.50"}))
    run = project.run(LINE, drivers={"model": model})
    assert run.outputs("r") == {"data": {"total": "12.50", "date": ""}}


def test_read_image_bad_fields_fail_before_the_model(project: Any) -> None:
    project.write("data/receipt.png", PNG)
    model = project.model()
    line = "  WHEN total, total are read from the image data/receipt.png\n    AS [r]\n"
    run = project.run(line, drivers={"model": model})
    assert run.status == "failed" and "the fields must be non-empty, different names" in (
        run.explain()
    )
    assert model.calls == []


def test_read_image_an_answer_that_is_not_an_object_fails(project: Any, completion: Any) -> None:
    project.write("data/receipt.png", PNG)
    model = project.model(completion(["12.50"]))
    run = project.run(LINE, drivers={"model": model})
    assert run.status == "failed" and "the model did not answer with an object" in run.explain()


def test_read_image_a_dry_run_skips_it(project: Any) -> None:
    project.write("data/receipt.png", PNG)
    model = project.model()
    run = project.run(LINE, drivers={"model": model}, dry_run=True)
    assert run.outputs("r") == {"data": {}} and model.calls == []
