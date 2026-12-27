"""`WHEN {subject} is screened for instructions`: does outside
text give orders to an AI model?"""

from __future__ import annotations

from typing import Any

from skein import Result, When

from skein_steps_ai import screening


class ScreenText(When):
    """Check a text for orders to an AI model with rules: known phrases, hidden characters and
    hidden markup. No model is asked.

    `flagged` says whether something was found and `reasons` says what. It finds some attempts;
    it does not make a prompt safe.

    A table of one row under the line can give `phrases` (more phrases for the rules: a list, a
    text with commas, or a `File` that holds a list)."""

    pattern = "{subject} is screened for instructions"
    params = {
        "subject": "The text from outside, before it goes into a prompt.",
    }
    examples = ["WHEN {ticket.text} is screened for instructions"]
    drivers = {"files": ["read"]}
    optional_drivers = ["files"]
    outputs = screening.OUTPUTS
    dry_outputs = screening.DRY_OUTPUTS
    cache = True

    def run(self, ctx: Any, subject: str, table: Any = ()) -> Result:
        return screening.screened(ctx, subject, table)
