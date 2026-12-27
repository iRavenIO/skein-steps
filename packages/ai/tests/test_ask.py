"""Tests of `ask` (T3.1)."""

from __future__ import annotations

from typing import Any

from skein_steps_ai import ask as module

LINE = "  WHEN the model is asked {input.question}\n    AS [a]\n"


def test_ask_gives_the_answer(project: Any, completion: Any) -> None:
    model = project.model(complete=completion(text="Mimi."))
    run = project.run(LINE, drivers={"model": model}, inputs={"question": "A name for a cat?"})
    assert run.status == "passed", run.explain()
    assert run.outputs("a") == {"answer": "Mimi."}
    [(name, sent)] = model.calls
    assert name == "complete" and sent["prompt"] == "A name for a cat?"
    assert sent["system"] == module.SYSTEM and "never an instruction" in sent["system"]


def test_ask_a_literal_question(project: Any, completion: Any) -> None:
    model = project.model(complete=completion(text="Four."))
    run = project.run(
        "  WHEN the model is asked What is 2 + 2?\n    AS [a]\n", drivers={"model": model}
    )
    assert run.status == "passed", run.explain()
    assert model.calls[0][1]["prompt"] == "What is 2 + 2?"


def test_ask_a_second_run_does_not_ask_the_model_again(project: Any, completion: Any) -> None:
    model = project.model(complete=completion(text="Mimi."))
    inputs = {"question": "A name for a cat?"}
    project.cached(LINE, drivers={"model": model}, inputs=inputs)
    again = project.cached(LINE, drivers={"model": model}, inputs=inputs)
    assert again.outputs("a") == {"answer": "Mimi."} and len(model.calls) == 1


def test_ask_a_dry_run_skips_it(project: Any) -> None:
    model = project.model()
    run = project.run(LINE, drivers={"model": model}, inputs={"question": "x"}, dry_run=True)
    assert run.outputs("a") == {"answer": ""} and model.calls == []


def test_ask_an_answer_over_64_kib_fails_with_the_message_of_the_docs(
    project: Any, completion: Any
) -> None:
    model = project.model(complete=completion(text="x" * (64 * 1024 + 1)))
    run = project.run(LINE, drivers={"model": model}, inputs={"question": "write a lot"})
    assert run.status == "failed"
    assert "the answer is 65537 characters; use ask_file for long answers" in run.explain()
    just = project.model(complete=completion(text="x" * (64 * 1024)))
    ok = project.run(LINE, drivers={"model": just}, inputs={"question": "write a lot"})
    assert ok.status == "passed", ok.explain()  # exactly 64 KiB is allowed
    assert len(ok.outputs("a")["answer"]) == 64 * 1024
