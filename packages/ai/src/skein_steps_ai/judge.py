"""`THEN {answer} is judged with the rubric`: a model checks a value against a rubric."""

from __future__ import annotations

from typing import Any

from skein import Result, Then

from skein_steps_ai import judging

SYSTEM = judging.SYSTEM


class Judge(Then):
    """Judge a value with a rubric (the doc string of the line). Code 2 when it fails.

    `issues` has one `{claim, problem}` for each claim that the rubric does not support."""

    pattern = "{answer} is judged with the rubric"
    params = {"answer": "The value to judge. The rubric is the doc string of the line."}
    examples = ["THEN {fix.patch} is judged with the rubric"]
    drivers = {"model": ["structured"]}
    schemas = {"judgement": judging.SCHEMA}
    outputs = judging.OUTPUTS
    dry_outputs = judging.DRY_OUTPUTS
    codes = {2: "rejected"}
    cache = True
    SYSTEM = SYSTEM

    def run(self, ctx: Any, answer: str, text: str = "") -> Result:
        return judging.verdict(ctx, text, answer, None, self.SYSTEM)
