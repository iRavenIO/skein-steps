"""`WHEN each row of the part {part:slice} is classified by {column} as one of {labels:list}`."""

from __future__ import annotations

from typing import Any

from skein import File, Result, Slice, When

from skein_steps_ai.prompts import DATA_RULE, LABEL_SCHEMAS
from skein_steps_ai.row_labels import classify_stream

SYSTEM = (
    "You classify texts. Choose exactly one of the given labels, the one that fits best, "
    f"and say why in one short sentence. {DATA_RULE}"
)


class ClassifySlice(When):
    """Classify the rows of one part of a large file (a pass of an outline over batches)."""

    pattern = "each row of the part {part:slice} is classified by {column} as one of {labels:list}"
    params = {
        "part": "The part of the file: the item of an outline with `IN BATCHES OF`.",
        "column": "The column that holds the text to classify.",
        "labels": "The labels to choose from, separated by commas.",
    }
    examples = [
        "WHEN each row of the part {part} is classified by text as one of bug, billing, question"
    ]
    drivers = {"files": ["slice", "writer"], "model": ["structured"]}
    schemas = LABEL_SCHEMAS
    outputs = {"output": File, "rows": int, "counts": dict}
    dry_outputs = {"output": File("part.jsonl"), "rows": 0, "counts": {}}
    cache = True
    SYSTEM = SYSTEM
    row_attempts = 3  # tries of one row before the step fails (a retryable model error)

    def run(self, ctx: Any, part: Slice, column: str, labels: list[str]) -> Result:
        rows = ctx.drivers.files.slice(part.rows.to_json(), part.start, part.stop)
        return classify_stream(
            ctx,
            rows,
            ctx.workdir / f"part-{part.start}.jsonl",
            column,
            labels,
            self.SYSTEM,
            self.row_attempts,
            first_row=part.start + 1,
        )
