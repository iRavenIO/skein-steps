"""`WHEN {subject} is screened for instructions at {min_confidence}`: rules, then a model."""

from __future__ import annotations

from typing import Any

from skein import Result, When

from skein_steps_ai import choosing, screening


class ScreenTextAt(When):
    """Check a text for orders to an AI model with rules, as `screen_text`, and ask a model
    when the rules find nothing.

    The `decide` driver answers when the project has one, else the `model` driver. `confidence`
    is the probability that the text gives orders, or nothing when no model was asked. The text
    is flagged when that is the more likely answer and is at least the confidence of the line.
    It finds some attempts; it does not make a prompt safe.

    A table of one row under the line can give `phrases` (more phrases for the rules: a list, a
    text with commas, or a `File` that holds a list) and `always_model`
    (`true` asks the model also when the rules found something)."""

    pattern = "{subject} is screened for instructions at {min_confidence:float}"
    params = {
        "subject": "The text from outside, before it goes into a prompt.",
        "min_confidence": "The confidence from which the text is flagged, from 0 to 1.",
    }
    examples = ["WHEN {ticket.text} is screened for instructions at 0.7"]
    drivers = choosing.DRIVERS
    optional_drivers = choosing.OPTIONAL_DRIVERS
    schemas = choosing.SCHEMAS
    rules = {"min_confidence": "required|number|min:0|max:1"}
    outputs = screening.OUTPUTS
    dry_outputs = screening.DRY_OUTPUTS
    cache = True

    def run(self, ctx: Any, subject: str, min_confidence: float, table: Any = ()) -> Result:
        return screening.screened(ctx, subject, table, min_confidence)
