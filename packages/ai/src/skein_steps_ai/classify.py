"""`WHEN {text} is classified as one of {labels}`: one label for one text."""

from __future__ import annotations

from typing import Any

from skein import Result, When

from skein_steps_ai import choosing

SYSTEM = choosing.SYSTEM


class Classify(When):
    """Classify a text as one of a list of labels, with a probability for each label.

    The `decide` driver answers when the project has one, else the `model` driver, whose
    probabilities are its own guess (`calibrated` is false). The doc string, when there is one,
    says how to choose."""

    pattern = "{subject} is classified as one of {labels:any}"
    params = {
        "subject": "The text to classify.",
        "labels": "The labels: a text with commas, a list of texts or of objects with `label`, "
        "`description` and `examples`, or a `File` that holds such a list.",
    }
    examples = [
        "WHEN {ticket.text} is classified as one of bug, billing, question",
        "WHEN {ticket.text} is classified as one of {config.ticket_labels}",
    ]
    drivers = choosing.DRIVERS
    optional_drivers = choosing.OPTIONAL_DRIVERS
    schemas = choosing.SCHEMAS
    outputs = choosing.OUTPUTS
    dry_outputs = choosing.DRY_OUTPUTS
    cache = True
    SYSTEM = SYSTEM

    def run(self, ctx: Any, subject: str, labels: Any, text: str = "") -> Result:
        return choosing.classified(ctx, subject, labels, text, self.SYSTEM)
