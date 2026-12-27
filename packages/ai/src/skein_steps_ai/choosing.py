"""What `classify`, `classify_at` and `screen_text_at` share: one label with probabilities, from
the `decide` driver when the project has one, else from the `model` driver."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from skein import Result

from skein_steps_ai.failing import Failed
from skein_steps_ai.prompts import DATA_RULE, Label, labels_of, tag

SYSTEM = (
    "You classify texts. Choose exactly one of the given labels, the one that fits best, "
    "say why in one short sentence, and give each label the probability (0 to 1) that it is "
    f"the right one. When there is a <guidance>, it says how to choose. {DATA_RULE}"
)

DRIVERS = {"decide": ["decide"], "model": ["structured"], "files": ["read"]}
OPTIONAL_DRIVERS = ["decide", "model", "files"]
OUTPUTS: dict[str, Any] = {
    "label": str,
    "reason": str,
    "probs": dict,
    "confidence": "required|number|min:0|max:1",
    "calibrated": bool,
    "sure": bool,
}
DRY_OUTPUTS: dict[str, Any] = {
    "label": "",
    "reason": "",
    "probs": {},
    "confidence": 0.0,
    "calibrated": False,
    "sure": True,
}


@dataclass(frozen=True)
class Choice:
    label: str
    reason: str
    probs: dict[str, float]
    calibrated: bool

    @property
    def confidence(self) -> float:
        return self.probs[self.label]


def schema(labels: Sequence[str]) -> dict[str, Any]:
    """The answer of a model. The probabilities are a list: a provider can refuse a label as
    the name of a property. Without labels, the fixed part."""
    label: dict[str, Any] = {"type": "string", "description": "One of the labels."}
    if labels:
        label["enum"] = list(labels)
    return {
        "type": "object",
        "properties": {
            "label": label,
            "reason": {"type": "string", "description": "One short sentence that says why."},
            "probabilities": {
                "type": "array",
                "description": "Each label once, with the probability that it is the right one.",
                "items": {
                    "type": "object",
                    "properties": {"label": label, "probability": {"type": "number"}},
                    "required": ["label", "probability"],
                },
            },
        },
        "required": ["label", "reason", "probabilities"],
    }


# The labels of the line are added as an `enum` at run time.
SCHEMAS = {"classification": schema(())}


def classified(
    ctx: Any, text: str, labels: Any, guidance: str, system: str, at: float | None = None
) -> Result:
    """The result of a line that classifies a text; `at` is the confidence it asks for."""
    try:
        choice = choose(ctx, text, labels_of(labels, ctx), guidance, system)
    except Failed as error:
        return Result.fail(str(error))
    return Result(
        0,
        outputs={
            "label": choice.label,
            "reason": choice.reason,
            "probs": choice.probs,
            "confidence": choice.confidence,
            "calibrated": choice.calibrated,
            "sure": at is None or choice.confidence >= at,
        },
    )


def choose(ctx: Any, text: str, labels: list[Label], guidance: str, system: str) -> Choice:
    """The label that fits the text best. Raises `Failed`."""
    if "decide" in ctx.drivers:
        return _decide(ctx, text, labels, guidance)
    if "model" in ctx.drivers:
        return _ask(ctx, text, labels, guidance, system)
    raise Failed("bind the driver `decide` or the driver `model` in skein.toml")


def _decide(ctx: Any, text: str, labels: list[Label], guidance: str) -> Choice:
    question: dict[str, Any] = {
        "type": "choice",
        "options": [label.label for label in labels],
        "instructions": guidance.strip() or "Which label fits the text best?",
    }
    criteria = {
        label.label: str(label).removeprefix(f"{label.label}: ")
        for label in labels
        if label.description or label.examples
    }
    if criteria:
        question["criteria"] = criteria
    answer = ctx.drivers.decide.decide(text, {"label": question})["label"]
    return Choice(answer.answer, "", dict(answer.probs), answer.calibrated)


def _ask(ctx: Any, text: str, labels: list[Label], guidance: str, system: str) -> Choice:
    names = [label.label for label in labels]
    described = any(label.description or label.examples for label in labels)
    listed = "\n".join(f"- {label}" for label in labels) if described else ", ".join(names)
    parts = [tag("labels", listed)]
    if guidance.strip():
        parts.append(tag("guidance", guidance.strip()))
    prompt = "\n".join([*parts, tag("text", text), "Which label fits?"])
    data = ctx.drivers.model.structured(
        prompt, schema(names), system=system, name="classification"
    ).data
    label = data.get("label") if isinstance(data, dict) else None
    if label not in names:
        raise Failed(f"the model answered {label}, not one of {', '.join(names)}")
    probs = _normalised(data.get("probabilities"), names)
    best = max(probs.values())
    if probs[label] < best:
        likely = next(name for name in names if probs[name] == best)
        ctx.log.warning(
            "the model chose another label than the one it gave the highest probability",
            chosen=label,
            used=likely,
        )
        label = likely
    return Choice(label, str(data.get("reason", "")), probs, False)


def _normalised(given: Any, names: list[str]) -> dict[str, float]:
    """One probability for each label; they sum to 1. Equal ones when the model gave none."""
    found = dict.fromkeys(names, 0.0)
    for item in given if isinstance(given, list) else []:
        name = item.get("label") if isinstance(item, dict) else None
        value = item.get("probability") if name in found else None
        if isinstance(value, int | float) and not isinstance(value, bool) and value > 0:
            found[str(name)] = min(float(value), 1e6) if math.isfinite(value) else 0.0
    total = sum(found.values())
    if total <= 0:
        return dict.fromkeys(names, 1 / len(names))
    return {name: value / total for name, value in found.items()}
