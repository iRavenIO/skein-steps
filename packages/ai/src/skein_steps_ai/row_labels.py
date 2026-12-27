"""The loop of the steps that classify the rows of a file one by one (`classify_rows`, and
`classify_slice` for a part of one): one `structured` call per row, a retry of a row, and the
rows written as they are classified, so memory does not grow with the file."""

from __future__ import annotations

import time
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from skein import File, Result
from skein.sdk.driver import DriverError

from skein_steps_ai.failing import Failed
from skein_steps_ai.prompts import check_labels, label_schema, tag

# Seconds before the first retry of a row; the wait doubles at each further retry. Tests set it
# to 0.
WAIT = 1.0
REPORT_EVERY = 100


def classify_stream(
    ctx: Any,
    rows: Iterable[Any],
    target: Path,
    column: str,
    labels: list[str],
    system: str,
    row_attempts: int,
    first_row: int = 1,
) -> Result:
    """Classify `rows` by the text in `column` and write each row, with `label` and `reason`
    added, to `target` through the files driver (atomic: a failed step leaves no file).

    `first_row` is the number of the first row in its file, for messages."""
    problem = check_labels(labels)
    if problem:
        return Result.fail(problem)
    schema = label_schema(labels)
    counts: Counter[str] = Counter()
    done = 0
    try:
        with ctx.drivers.files.writer(str(target)) as out:
            for number, row in enumerate(rows, start=first_row):
                if not isinstance(row, dict) or column not in row:
                    raise Failed(f"row {number} has no column {column!r}")
                answer = _ask(ctx, row[column], labels, schema, system, row_attempts, number)
                label = answer.data.get("label") if isinstance(answer.data, dict) else None
                if label not in labels:
                    raise Failed(
                        f"row {number}: the model answered {label}, not one of {', '.join(labels)}"
                    )
                out.write({**row, "label": label, "reason": str(answer.data.get("reason", ""))})
                counts[label] += 1
                done += 1
                ctx.log.debug("row classified", row=number, label=label)
                if done % REPORT_EVERY == 0:
                    ctx.log.info("rows classified", rows=done)
    except Failed as error:
        return Result.fail(str(error))
    ctx.log.info("rows classified", rows=done)
    return Result(0, outputs={"output": File(target), "rows": done, "counts": dict(counts)})


def _ask(
    ctx: Any,
    text: Any,
    labels: list[str],
    schema: dict[str, Any],
    system: str,
    attempts: int,
    row: int,
) -> Any:
    prompt = f"{tag('labels', ', '.join(labels))}\n{tag('text', text)}\nWhich label fits?"
    for attempt in range(1, attempts + 1):
        try:
            return ctx.drivers.model.structured(
                prompt, schema, system=system, name="classification"
            )
        except DriverError as error:
            if not error.retryable or attempt == attempts:
                raise DriverError(
                    f"row {row}: {error.message}", error.retryable, error.kind, error.retry_after_s
                ) from None
            wait = WAIT * 2 ** (attempt - 1)
            ctx.log.warning(
                "row will be tried again",
                row=row,
                attempt=attempt,
                wait_s=wait,
                error=error.message,
            )
            if wait:
                time.sleep(wait)
    raise AssertionError("unreachable")  # pragma: no cover
