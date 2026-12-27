"""Probabilities, the threshold and the backends of `classify` and `classify_at` (T10.5)."""

from __future__ import annotations

from typing import Any

import pytest
from skein.testing import fake
from skein_drivers_decide import Decide

LABELS = [
    {"label": "bug", "description": "something does not work", "examples": ["It crashes."]},
    {"label": "billing"},
]
LINE = "  WHEN {input.text} is classified as one of {input.labels} at 0.7\n    AS [c]\n"
INPUTS = {"text": "It crashes.", "labels": LABELS}


def guess(completion: Any, label: str, **probabilities: float) -> Any:
    listed = [{"label": name, "probability": p} for name, p in probabilities.items()]
    return completion({"label": label, "reason": "why", "probabilities": listed})


def decider(bug: float) -> Any:
    probs = {"bug": bug, "billing": 1 - bug}
    answer = {
        "answer": max(probs, key=lambda name: probs[name]),
        "probs": probs,
        "confidence": max(probs.values()),
        "calibrated": True,
    }
    return fake(Decide, answers={"decide": {"label": answer}})


@pytest.mark.parametrize(("bug", "sure"), [(0.9, True), (0.7, True), (0.6, False)])
def test_a_decision_model_answers_when_there_is_one(project: Any, bug: float, sure: bool) -> None:
    decide, model = decider(bug), project.model()
    run = project.run(LINE, drivers={"decide": decide, "model": model}, inputs=INPUTS)
    assert run.status == "passed", run.explain()
    [(_, sent)] = decide.calls
    assert sent["state"] == "It crashes."
    assert sent["questions"]["label"] == {
        "type": "choice",
        "options": ["bug", "billing"],
        "instructions": "Which label fits the text best?",
        "criteria": {"bug": "something does not work (for example: It crashes.)"},
    }
    outputs = run.outputs("c")
    assert outputs["label"] == "bug" and outputs["calibrated"] is True
    assert outputs["confidence"] == pytest.approx(bug) and outputs["sure"] is sure
    assert model.calls == []


def test_the_threshold_is_a_reference(project: Any) -> None:
    config = project.root / "skein.toml"
    config.write_text(config.read_text() + "\n[config]\nmin_confidence = 0.8\n")
    body = LINE.replace("at 0.7", "at {config.min_confidence}")
    for bug, sure in ((0.9, True), (0.75, False)):
        run = project.run(body, drivers={"decide": decider(bug)}, inputs=INPUTS)
        assert run.status == "passed", run.explain()
        assert run.outputs("c")["sure"] is sure


def test_the_doc_string_is_the_guidance(project: Any, completion: Any) -> None:
    body = LINE + '    """\n    A crash is always a bug.\n    """\n'
    decide = decider(0.9)
    run = project.run(body, drivers={"decide": decide}, inputs=INPUTS)
    assert run.status == "passed", run.explain()
    assert decide.calls[0][1]["questions"]["label"]["instructions"] == "A crash is always a bug."
    model = project.model(guess(completion, "bug", bug=1))
    project.run(body, drivers={"model": model}, inputs=INPUTS)
    assert "<guidance>A crash is always a bug.</guidance>" in model.calls[0][1]["prompt"]


@pytest.mark.parametrize(
    ("given", "probs", "sure"),
    [
        ({"bug": 8, "billing": 2}, {"bug": 0.8, "billing": 0.2}, True),
        ({"bug": 0.3, "billing": 0.3}, {"bug": 0.5, "billing": 0.5}, False),
        ({"bug": 0, "billing": 0}, {"bug": 0.5, "billing": 0.5}, False),
        ({}, {"bug": 0.5, "billing": 0.5}, False),
        ({"bug": 0.9, "billing": -1}, {"bug": 1.0, "billing": 0.0}, True),
    ],
)
def test_the_probabilities_of_a_model_sum_to_one(
    project: Any, completion: Any, given: Any, probs: dict[str, float], sure: bool
) -> None:
    model = project.model(guess(completion, "bug", **given))
    run = project.run(LINE, drivers={"model": model}, inputs=INPUTS)
    outputs = run.outputs("c")
    assert outputs["probs"] == pytest.approx(probs) and outputs["sure"] is sure
    assert outputs["calibrated"] is False and outputs["reason"] == "why"


def test_the_most_probable_label_wins_with_a_warning(project: Any, completion: Any) -> None:
    model = project.model(guess(completion, "bug", bug=0.2, billing=0.8))
    run = project.run(LINE, drivers={"model": model}, inputs=INPUTS)
    assert run.outputs("c")["label"] == "billing" and run.outputs("c")["sure"] is True
    assert any(r["level"] == "warning" and "another label" in r["message"] for r in run.log)


def test_without_a_threshold_the_label_is_always_sure(project: Any, completion: Any) -> None:
    model = project.model(guess(completion, "bug", bug=0.5, billing=0.5))
    run = project.run(LINE.replace(" at 0.7", ""), drivers={"model": model}, inputs=INPUTS)
    assert run.outputs("c")["sure"] is True and run.outputs("c")["confidence"] == 0.5


def test_a_threshold_outside_0_to_1_fails(project: Any) -> None:
    model = project.model()
    run = project.run(LINE.replace("0.7", "7"), drivers={"model": model}, inputs=INPUTS)
    assert run.status != "passed" and "min_confidence" in run.explain()
    assert model.calls == []


def test_an_answer_of_the_model_is_not_reused_for_a_decision_model(
    project: Any, completion: Any
) -> None:
    model = project.model(guess(completion, "billing", billing=1))
    first = project.cached(LINE, drivers={"model": model}, inputs=INPUTS)
    decide = decider(0.9)
    second = project.cached(LINE, drivers={"decide": decide, "model": model}, inputs=INPUTS)
    assert first.outputs("c")["label"] == "billing"
    assert second.outputs("c")["label"] == "bug" and len(decide.calls) == 1
