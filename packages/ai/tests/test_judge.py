"""Tests of `judge` (T3.2)."""

from __future__ import annotations

from typing import Any

from skein_steps_ai import judge as module

PLAIN = '''  THEN {input.answer} is judged with the rubric
    """
    Pass if the answer is polite.
    """
    AS [verdict]
'''

LOOP = '''  SCENARIO: Main
    THEN {input.answer} is judged with the rubric
      """
      Pass if the answer is polite.
      """
      AS [verdict]
      ON [rejected]
        GO to [Main] AT MOST 2 TIMES
'''


def verdict(
    completion: Any,
    passed: bool,
    score: float = 1.0,
    reason: str = "ok",
    issues: tuple[dict[str, str], ...] = (),
) -> Any:
    return completion({"passed": passed, "score": score, "reason": reason, "issues": list(issues)})


def test_judge_passed_gives_code_0_and_the_verdict(project: Any, completion: Any) -> None:
    model = project.model(verdict(completion, True, 0.9, "polite"))
    run = project.run(PLAIN, drivers={"model": model}, inputs={"answer": "Thank you!"})
    assert run.status == "passed", run.explain()
    assert run.outputs("verdict") == {
        "passed": True,
        "score": 0.9,
        "reason": "polite",
        "issues": [],
    }
    [(_, sent)] = model.calls
    assert (
        "<rubric>\nPass if the answer is polite.\n</rubric>"
        in sent["prompt"].replace("<rubric>", "<rubric>\n").replace("</rubric>", "\n</rubric>")
        or "Pass if the answer is polite." in sent["prompt"]
    )
    assert "<answer>Thank you!</answer>" in sent["prompt"] and sent["system"] == module.SYSTEM


def test_judge_not_passed_is_code_2_and_a_route_can_loop_until_the_cap(
    project: Any, completion: Any
) -> None:
    no, yes = verdict(completion, False, 0.2, "rude"), verdict(completion, True, 0.8, "better")
    model = project.model(no, no, yes)
    run = project.run(LOOP, drivers={"model": model}, inputs={"answer": "Go away."})
    assert run.status == "passed", run.explain()
    assert len(model.calls) == 3 and run.outputs("verdict")["passed"] is True
    capped = project.model(no)
    again = project.run(LOOP, drivers={"model": capped}, inputs={"answer": "Go away."})
    assert len(capped.calls) == 3  # the loop cap (2 times) is spent: 1 call + 2 more
    assert again.status == "failed" and again.failure is not None
    assert again.failure.reason == "loop_cap" and again.failure.code == 2


def test_judge_a_rejection_without_a_route_is_an_outcome_and_the_run_goes_on(
    project: Any, completion: Any
) -> None:
    model = project.model(verdict(completion, False, 0.1, "bad"))
    run = project.run(PLAIN, drivers={"model": model}, inputs={"answer": "x"})
    assert run.status == "passed", run.explain()
    assert run.outputs("verdict") == {
        "passed": False,
        "score": 0.1,
        "reason": "bad",
        "issues": [],
    }
    assert len(model.calls) == 1  # a declared code is an outcome: not retried
    assert run.dir is not None
    result = (run.dir / "steps/0001-verdict/attempt-1/result.json").read_text()
    assert '"code": 2' in result


def test_judge_a_line_without_a_doc_string_fails_without_asking_the_model(project: Any) -> None:
    model = project.model()
    run = project.run(
        "  THEN {input.answer} is judged with the rubric\n    AS [verdict]\n",
        drivers={"model": model},
        inputs={"answer": "x"},
    )
    assert run.status == "failed" and "needs a rubric" in run.explain()
    assert model.calls == []
    assert run.dir is not None and len(list(run.dir.glob("steps/*-verdict/attempt-*"))) == 1


def test_judge_a_score_outside_0_to_1_is_clamped_and_logged(project: Any, completion: Any) -> None:
    model = project.model(verdict(completion, True, 1.4, "very good"))
    run = project.run(PLAIN, drivers={"model": model}, inputs={"answer": "Lovely"})
    assert run.status == "passed", run.explain()
    assert run.outputs("verdict")["score"] == 1.0
    warnings = [r for r in run.log if r["level"] == "warning" and "clamped" in r["message"]]
    assert warnings and warnings[0]["fields"]["score"] == 1.4
    low = project.model(verdict(completion, False, -3, "worse"))
    again = project.run(PLAIN, drivers={"model": low}, inputs={"answer": "x"})
    assert again.outputs("verdict")["score"] == 0.0 and again.outputs("verdict")["passed"] is False


def test_judge_a_second_run_is_cached_and_a_dry_run_passes(project: Any, completion: Any) -> None:
    model = project.model(verdict(completion, True))
    inputs = {"answer": "Thanks"}
    project.cached(PLAIN, drivers={"model": model}, inputs=inputs)
    project.cached(PLAIN, drivers={"model": model}, inputs=inputs)
    assert len(model.calls) == 1
    quiet = project.model()
    dry = project.run(PLAIN, drivers={"model": quiet}, inputs=inputs, dry_run=True)
    assert dry.outputs("verdict") == {
        "passed": True,
        "score": 1.0,
        "reason": "",
        "issues": [],
    }
    assert quiet.calls == []


def test_judge_an_answer_that_is_not_a_verdict_fails(project: Any, completion: Any) -> None:
    model = project.unchecked({"score": 1.0})
    run = project.run(PLAIN, drivers={"model": model}, inputs={"answer": "x"})
    assert run.status == "failed" and "passed, score and reason" in run.explain()


def test_judge_gives_the_issues_of_the_model(project: Any, completion: Any) -> None:
    issue = {"claim": "Refunds take a day.", "problem": "The rubric says 14 days."}
    model = project.model(verdict(completion, False, 0.2, "wrong", (issue,)))
    run = project.run(PLAIN, drivers={"model": model}, inputs={"answer": "Refunds take a day."})
    assert run.outputs("verdict")["issues"] == [issue]
