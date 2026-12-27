"""`WHEN each row of {source:file} is classified by {column} ... into {name}`."""

from __future__ import annotations

from pathlib import PurePath
from typing import Any

from skein import File, Result, When

from skein_steps_ai.prompts import DATA_RULE, LABEL_SCHEMAS
from skein_steps_ai.row_labels import classify_stream

SYSTEM = (
    "You classify texts. Choose exactly one of the given labels, the one that fits best, "
    f"and say why in one short sentence. {DATA_RULE}"
)


class ClassifyRows(When):
    """Classify every row of a file with a model and write the rows with a label and a reason."""

    pattern = (
        "each row of {source:file} is classified by {column} as one of {labels:list} into {name}"
    )
    params = {
        "source": "The CSV, TSV or JSONL file whose rows are classified.",
        "column": "The column that holds the text to classify.",
        "labels": "The labels to choose from, separated by commas.",
        "name": "The name of the file to write (`.jsonl` recommended), not a path.",
    }
    examples = [
        "WHEN each row of data/tickets.csv is classified by text as one of "
        "bug, billing, question into triaged.jsonl"
    ]
    drivers = {"files": ["rows", "writer"], "model": ["structured"]}
    schemas = LABEL_SCHEMAS
    outputs = {"output": File, "rows": int, "counts": dict}
    dry_outputs = {"output": File("classified.jsonl"), "rows": 0, "counts": {}}
    cache = True
    SYSTEM = SYSTEM
    row_attempts = 3  # tries of one row before the step fails (a retryable model error)

    def run(self, ctx: Any, source: File, column: str, labels: list[str], name: str) -> Result:
        if not name or name != PurePath(name).name or name in (".", ".."):
            return Result.fail(f"{name!r} is not a file name; give a name, not a path")
        rows = ctx.drivers.files.rows(str(source.path))
        return classify_stream(
            ctx, rows, ctx.workdir / name, column, labels, self.SYSTEM, self.row_attempts
        )
