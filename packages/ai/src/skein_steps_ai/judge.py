"""`THEN {answer} is judged with the rubric`: a model checks a value against a rubric."""

from __future__ import annotations

from typing import Any

from skein import Result, Then

from skein_steps_ai.prompts import DATA_RULE, tag

SYSTEM = (
    "You are a strict judge. Decide whether the answer meets the rubric. Give passed, a score "
    f"from 0 (does not meet it) to 1 (meets it fully), and one short sentence that says why. "
    f"{DATA_RULE}"
)

SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "passed": {"type": "boolean"},
        "score": {"type": "number", "description": "From 0 to 1."},
        "reason": {"type": "string"},
    },
    "required": ["passed", "score", "reason"],
}


class Judge(Then):
    """Judge a value with a rubric (the doc string of the line). Code 2 when it fails."""

    pattern = "{answer} is judged with the rubric"
    params = {"answer": "The value to judge. The rubric is the doc string of the line."}
    examples = ["THEN {fix.patch} is judged with the rubric"]
    drivers = {"model": ["structured"]}
    outputs = {"passed": bool, "score": "required|number|min:0|max:1", "reason": str}
    dry_outputs = {"passed": True, "score": 1.0, "reason": ""}
    codes = {2: "rejected"}
    cache = True
    SYSTEM = SYSTEM

    def run(self, ctx: Any, answer: str, text: str = "") -> Result:
        if not text.strip():
            return Result.fail("the line needs a rubric: write it as a doc string under the line")
        prompt = f"{tag('rubric', text)}\n{tag('answer', answer)}\nDoes the answer meet the rubric?"
        reply = ctx.drivers.model.structured(prompt, SCHEMA, system=self.SYSTEM, name="judgement")
        data = reply.data
        if not isinstance(data, dict) or not isinstance(data.get("passed"), bool):
            return Result.fail("the model did not answer with passed, score and reason")
        raw = data.get("score")
        score = float(raw) if isinstance(raw, int | float) and not isinstance(raw, bool) else 0.0
        clamped = min(1.0, max(0.0, score))
        if clamped != score:
            ctx.log.warning("the score is outside 0 to 1 and was clamped", score=score)
        outputs = {
            "passed": data["passed"],
            "score": clamped,
            "reason": str(data.get("reason", "")),
        }
        return Result(0 if data["passed"] else 2, outputs=outputs)
