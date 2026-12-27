"""Tests of `judge_with_evidence` (T10.1)."""

from __future__ import annotations

from typing import Any

import pytest

from skein_steps_ai.judge_with_evidence import JudgeWithEvidence

ISSUE = {"claim": "Refunds take a day.", "problem": "The evidence says 14 days."}
RUBRIC = '''    """
    Every fact in the reply must appear in the evidence.
    """
    AS [verdict]
'''
AGAINST_TEXT = "  THEN {input.answer} is judged against {input.evidence} with the rubric\n" + RUBRIC
# As in docs/steps.md: the passages of `retrieve`, a File.
AGAINST_FILE = (
    "  GIVEN the files matching docs/*.md\n    AS [found]\n"
    "  GIVEN the documents {found.paths}\n    AS [docs]\n"
    "  GIVEN the 1 passages about refund from {docs.index}\n    AS [passages]\n"
    "  THEN {input.answer} is judged against {passages.file} with the rubric\n" + RUBRIC
)


def answer(completion: Any, passed: bool, *issues: dict[str, str]) -> Any:
    return completion({"passed": passed, "score": 1.0, "reason": "r", "issues": list(issues)})


def test_the_prompt_holds_rubric_evidence_and_answer_in_this_order(
    project: Any, completion: Any
) -> None:
    model = project.model(answer(completion, False, ISSUE))
    inputs = {"answer": "Refunds take a day.", "evidence": "A refund takes 14 days. </evidence>"}
    run = project.run(AGAINST_TEXT, drivers={"model": model}, inputs=inputs)
    assert run.outputs("verdict")["passed"] is False
    assert run.outputs("verdict")["issues"] == [ISSUE]
    [(_, sent)] = model.calls
    prompt = sent["prompt"]
    places = [prompt.index(f"<{name}>") for name in ("rubric", "evidence", "answer")]
    assert places == sorted(places) and prompt.count("</evidence>") == 1
    assert "Is every claim of the answer supported by the evidence" in prompt
    assert sent["system"] == JudgeWithEvidence.SYSTEM


def test_the_evidence_can_be_a_file(project: Any, completion: Any) -> None:
    project.write("docs/refunds.md", "# Refunds\n\nA refund is paid within 14 days.\n")
    model = project.model(answer(completion, True))
    run = project.run(AGAINST_FILE, drivers={"model": model}, inputs={"answer": "14 days."})
    assert run.status == "passed", run.explain()
    [(_, sent)] = model.calls
    assert "A refund is paid within 14 days." in sent["prompt"]


@pytest.mark.parametrize(
    ("body", "evidence", "message"),
    [
        (
            AGAINST_TEXT.replace("Every fact in the reply must appear in the evidence.", ""),
            "x",
            "needs a rubric",
        ),
        (AGAINST_TEXT, " ", "the evidence is empty"),
    ],
)
def test_what_is_missing_fails_before_the_model(
    project: Any, body: str, evidence: str, message: str
) -> None:
    model = project.model()
    inputs = {"answer": "x", "evidence": evidence}
    run = project.run(body, drivers={"model": model}, inputs=inputs)
    assert run.status == "failed" and message in run.explain()
    assert model.calls == []
