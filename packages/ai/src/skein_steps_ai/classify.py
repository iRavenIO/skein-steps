"""`WHEN {text} is classified as one of {labels:list}`: one label for one text."""

from __future__ import annotations

from typing import Any

from skein import Result, When

from skein_steps_ai.prompts import DATA_RULE, check_labels, label_schema, tag

SYSTEM = (
    "You classify texts. Choose exactly one of the given labels, the one that fits best, "
    f"and say why in one short sentence. {DATA_RULE}"
)


class Classify(When):
    """Classify a text as one of a list of labels with a model."""

    pattern = "{text} is classified as one of {labels:list}"
    params = {
        "text": "The text to classify.",
        "labels": "The labels to choose from, separated by commas.",
    }
    examples = ["WHEN {ticket.text} is classified as one of bug, billing, question"]
    drivers = {"model": ["structured"]}
    outputs = {"label": str, "reason": str}
    dry_outputs = {"label": "", "reason": ""}
    cache = True
    SYSTEM = SYSTEM

    def run(self, ctx: Any, text: str, labels: list[str]) -> Result:
        problem = check_labels(labels)
        if problem:
            return Result.fail(problem)
        prompt = f"{tag('labels', ', '.join(labels))}\n{tag('text', text)}\nWhich label fits?"
        answer = ctx.drivers.model.structured(
            prompt, label_schema(labels), system=self.SYSTEM, name="classification"
        )
        label = answer.data.get("label") if isinstance(answer.data, dict) else None
        if label not in labels:
            return Result.fail(f"the model answered {label}, not one of {', '.join(labels)}")
        return Result(0, outputs={"label": label, "reason": str(answer.data.get("reason", ""))})
