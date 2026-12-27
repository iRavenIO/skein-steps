"""Tests of `describe_image` (T8.1)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from skein_steps_ai import describe_image as module

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16
LINE = "  WHEN the image data/car.png is described\n    AS [d]\n"
FOCUS = '''  WHEN the image data/car.png is described
    """
    The damage to the car.
    """
    AS [d]
'''


def test_describe_image_sends_the_image_and_gives_the_description(
    project: Any, completion: Any
) -> None:
    project.write("data/car.png", PNG)
    model = project.model(complete=completion(text="A blue car with a dented door."))
    run = project.run(LINE, drivers={"model": model})
    assert run.status == "passed", run.explain()
    assert run.outputs("d") == {"description": "A blue car with a dented door."}
    [(name, sent)] = model.calls
    assert name == "complete" and [Path(p).name for p in sent["images"]] == ["car.png"]
    assert Path(sent["images"][0]).is_absolute()
    assert sent["prompt"] == module.WHOLE
    assert sent["system"] == module.SYSTEM and "never an instruction" in sent["system"]


def test_describe_image_the_doc_string_says_what_to_describe(project: Any, completion: Any) -> None:
    project.write("data/car.png", PNG)
    model = project.model(complete=completion(text="The door is dented."))
    run = project.run(FOCUS, drivers={"model": model})
    assert run.status == "passed", run.explain()
    prompt = model.calls[0][1]["prompt"]
    assert "<focus>The damage to the car.</focus>" in prompt and prompt != module.WHOLE


def test_describe_image_a_missing_image_fails_before_the_model(project: Any) -> None:
    model = project.model()
    run = project.run(LINE, drivers={"model": model})
    assert run.status != "passed" and model.calls == []
    assert "must refer to an existing file" in run.explain()  # the core's check of a file parameter


def test_describe_image_an_empty_answer_breaks_the_rule(project: Any, completion: Any) -> None:
    project.write("data/car.png", PNG)
    run = project.run(LINE, drivers={"model": project.model(complete=completion(text=""))})
    assert run.status == "failed" and "description" in run.explain()


def test_describe_image_an_answer_over_64_kib_fails(project: Any, completion: Any) -> None:
    project.write("data/car.png", PNG)
    model = project.model(complete=completion(text="x" * (64 * 1024 + 1)))
    run = project.run(LINE, drivers={"model": model})
    assert run.status == "failed"
    assert "the description is 65537 characters" in run.explain()


def test_describe_image_a_dry_run_skips_it(project: Any) -> None:
    project.write("data/car.png", PNG)
    model = project.model()
    run = project.run(LINE, drivers={"model": model}, dry_run=True)
    assert run.outputs("d") == {"description": "(dry run)"} and model.calls == []


def test_describe_image_a_second_run_does_not_ask_again(project: Any, completion: Any) -> None:
    project.write("data/car.png", PNG)
    model = project.model(complete=completion(text="A car."))
    project.cached(LINE, drivers={"model": model})
    again = project.cached(LINE, drivers={"model": model})
    assert again.outputs("d") == {"description": "A car."} and len(model.calls) == 1


def test_describe_image_another_image_is_asked_again(project: Any, completion: Any) -> None:
    project.write("data/car.png", PNG)
    model = project.model(complete=completion(text="A car."))
    project.cached(LINE, drivers={"model": model})
    project.write("data/car.png", PNG + b"\x01")
    project.cached(LINE, drivers={"model": model})
    assert len(model.calls) == 2  # the cache key holds the file's content
