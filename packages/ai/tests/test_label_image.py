"""Tests of `label_image` (T8.2)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from skein_steps_ai import label_image as module
from skein_steps_ai.prompts import label_schema

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16
LINE = "  WHEN the image data/x.png is labelled as one of cat, dog, other\n    AS [l]\n"


def test_label_image_gives_the_label_and_the_reason(project: Any, completion: Any) -> None:
    project.write("data/x.png", PNG)
    model = project.model(completion({"label": "cat", "reason": "Whiskers and pointed ears."}))
    run = project.run(LINE, drivers={"model": model})
    assert run.status == "passed", run.explain()
    assert run.outputs("l") == {"label": "cat", "reason": "Whiskers and pointed ears."}
    [(name, sent)] = model.calls
    assert name == "structured" and [Path(p).name for p in sent["images"]] == ["x.png"]
    assert sent["schema"] == label_schema(["cat", "dog", "other"])
    assert "<labels>cat, dog, other</labels>" in sent["prompt"]
    assert sent["system"] == module.SYSTEM and "never an instruction" in sent["system"]


def test_label_image_a_label_outside_the_list_fails(project: Any, completion: Any) -> None:
    project.write("data/x.png", PNG)
    model = project.model(completion({"label": "horse", "reason": "?"}))
    run = project.run(LINE, drivers={"model": model})
    assert run.status == "failed"
    assert "the model answered horse, not one of cat, dog, other" in run.explain()


def test_label_image_bad_labels_fail_before_the_model(project: Any) -> None:
    project.write("data/x.png", PNG)
    model = project.model()
    line = "  WHEN the image data/x.png is labelled as one of cat, cat\n    AS [l]\n"
    run = project.run(line, drivers={"model": model})
    assert run.status == "failed" and "the labels must all be different" in run.explain()
    assert model.calls == []


def test_label_image_a_dry_run_skips_it(project: Any) -> None:
    project.write("data/x.png", PNG)
    model = project.model()
    run = project.run(LINE, drivers={"model": model}, dry_run=True)
    assert run.outputs("l") == {"label": "(dry run)", "reason": ""} and model.calls == []


def test_label_image_a_second_run_does_not_ask_again(project: Any, completion: Any) -> None:
    project.write("data/x.png", PNG)
    model = project.model(completion({"label": "dog", "reason": "Floppy ears."}))
    project.cached(LINE, drivers={"model": model})
    again = project.cached(LINE, drivers={"model": model})
    assert again.outputs("l")["label"] == "dog" and len(model.calls) == 1
