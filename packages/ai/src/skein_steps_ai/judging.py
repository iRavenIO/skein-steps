"""What `judge` and `judge_with_evidence` share: the prompt, the schema and the verdict."""

from __future__ import annotations

from typing import Any

from skein import Result

from skein_steps_ai.prompts import DATA_RULE, tag

SYSTEM = (
    "You are a strict judge. Decide whether the answer meets the rubric. Give passed, a score "
    "from 0 (does not meet it) to 1 (meets it fully), one short sentence that says why, and "
    "one issue for each claim of the answer that the rubric, or the evidence when there is "
    f"any, does not support. Give no issues when it passes. {DATA_RULE}"
)

SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "passed": {"type": "boolean"},
        "score": {"type": "number", "description": "From 0 to 1."},
        "reason": {"type": "string"},
        "issues": {
            "type": "array",
            "description": "The claims that are not supported; empty when it passed.",
            "items": {
                "type": "object",
                "properties": {"claim": {"type": "string"}, "problem": {"type": "string"}},
                "required": ["claim", "problem"],
            },
        },
    },
    "required": ["passed", "score", "reason", "issues"],
}

OUTPUTS: dict[str, Any] = {
    "passed": bool,
    "score": "required|number|min:0|max:1",
    "reason": str,
    "issues": list,
}
DRY_OUTPUTS: dict[str, Any] = {"passed": True, "score": 1.0, "reason": "", "issues": []}


def verdict(ctx: Any, rubric: str, answer: str, evidence: str | None, system: str) -> Result:
    """Ask the model; code 2 when the answer does not pass."""
    if not rubric.strip():
        return Result.fail("the line needs a rubric: write it as a doc string under the line")
    parts = [tag("rubric", rubric)]
    question = "Does the answer meet the rubric?"
    if evidence is not None:
        parts.append(tag("evidence", evidence))
        question = (
            "Is every claim of the answer supported by the evidence, and does it meet the rubric?"
        )
    prompt = "\n".join([*parts, tag("answer", answer), question])
    data = ctx.drivers.model.structured(prompt, SCHEMA, system=system, name="judgement").data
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
        "issues": _issues(data.get("issues")),
    }
    return Result(0 if data["passed"] else 2, outputs=outputs)


def _issues(given: Any) -> list[dict[str, str]]:
    return [
        {"claim": str(item.get("claim", "")), "problem": str(item.get("problem", ""))}
        for item in (given if isinstance(given, list) else [])
        if isinstance(item, dict)
    ]
