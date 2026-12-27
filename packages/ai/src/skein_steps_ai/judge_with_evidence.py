"""`THEN {answer} is judged against {evidence} with the rubric`: are the claims supported?"""

from __future__ import annotations

from typing import Any

from skein import File, Result, Then

from skein_steps_ai import judging


class JudgeWithEvidence(Then):
    """Judge a value against evidence, a text or a text file, with a rubric (the doc string of
    the line). Code 2 when it fails.

    `issues` has one `{claim, problem}` for each claim that the evidence does not support."""

    pattern = "{answer} is judged against {evidence:any} with the rubric"
    params = {
        "answer": "The value to judge. The rubric is the doc string of the line.",
        "evidence": "What the answer may claim: a text, or a `File` that holds it.",
    }
    examples = ["THEN {reply.text} is judged against {passages.file} with the rubric"]
    drivers = {"model": ["structured"], "files": ["read"]}
    schemas = {"judgement": judging.SCHEMA}
    outputs = judging.OUTPUTS
    dry_outputs = judging.DRY_OUTPUTS
    codes = {2: "rejected"}
    cache = True
    SYSTEM = judging.SYSTEM

    def run(self, ctx: Any, answer: str, evidence: Any, text: str = "") -> Result:
        if isinstance(evidence, File):
            evidence = ctx.drivers.files.read(str(evidence.path), "text")
        if not str(evidence).strip():
            return Result.fail("the evidence is empty")
        return judging.verdict(ctx, text, answer, str(evidence), self.SYSTEM)
