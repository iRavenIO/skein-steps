"""`WHEN {text} is classified as one of {labels} at {min_confidence}`: is the label sure?"""

from __future__ import annotations

from typing import Any

from skein import Result, When

from skein_steps_ai import choosing

SYSTEM = choosing.SYSTEM


class ClassifyAt(When):
    """Classify a text as one of a list of labels, and say whether the label is sure.

    As `classify`; `sure` is true when the confidence is at least the one asked for, so a route
    such as `ON the model is not [!sure]` can send the rest to a person."""

    pattern = "{subject} is classified as one of {labels:any} at {min_confidence:float}"
    params = {
        "subject": "The text to classify.",
        "labels": "The labels: a text with commas, a list of texts or of objects with `label`, "
        "`description` and `examples`, or a `File` that holds such a list.",
        "min_confidence": "The confidence from which the label is sure, from 0 to 1.",
    }
    examples = [
        "WHEN {ticket.text} is classified as one of bug, billing, question at 0.7",
        "WHEN {ticket.text} is classified as one of {config.ticket_labels} at 0.7",
    ]
    drivers = choosing.DRIVERS
    optional_drivers = choosing.OPTIONAL_DRIVERS
    schemas = choosing.SCHEMAS
    outputs = choosing.OUTPUTS
    dry_outputs = choosing.DRY_OUTPUTS
    rules = {"min_confidence": "required|number|min:0|max:1"}
    cache = True
    SYSTEM = SYSTEM

    def run(
        self, ctx: Any, subject: str, labels: Any, min_confidence: float, text: str = ""
    ) -> Result:
        return choosing.classified(ctx, subject, labels, text, self.SYSTEM, min_confidence)
