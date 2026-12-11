"""`THEN {output:file} is compared with {expected:file} by {key}`: accuracy against labels."""

from __future__ import annotations

from typing import Any

from skein import File, Result, then

from skein_steps_data.failing import Failed


def _text(value: Any) -> str:
    """A value as it is compared: text, trimmed, lower case (`None` is empty)."""
    return "" if value is None else str(value).strip().lower()


@then(
    "{output:file} is compared with {expected:file} by {key}",
    params={
        "output": "The file to check: CSV, TSV or JSONL.",
        "expected": "The labelled file, with the right values.",
        "key": "The column that matches a row of one file with a row of the other.",
    },
    examples=["THEN {triage.output} is compared with data/labels.csv by id"],
    drivers={"files": ["rows", "writer"]},
    outputs={"accuracy": dict, "rows": int, "missing": int, "report": File},
    dry_outputs={"accuracy": {}, "rows": 0, "missing": 0, "report": File("evaluation.jsonl")},
)
def evaluate(ctx: Any, output: File, expected: File, key: str) -> Result:
    """Compare an output file with a labelled file. Rows are matched by `key`; every other
    column that both files have is compared as trimmed lower-case text. Gives the accuracy of
    each column, and a report of every difference and every key the output lacks."""
    files = ctx.drivers.files
    labelled: dict[str, dict[str, Any]] = {}
    for number, row in enumerate(files.rows(str(expected.path)), start=1):
        if not isinstance(row, dict) or key not in row:
            return Result.fail(f"row {number} of {expected.name} has no column {key!r}")
        name = _text(row[key])
        if name in labelled:
            return Result.fail(f"the key {row[key]!r} is twice in {expected.name}")
        labelled[name] = row
    seen: set[str] = set()
    right: dict[str, int] = {}
    total: dict[str, int] = {}
    matched = 0
    try:
        with files.writer(str(ctx.workdir / "evaluation.jsonl")) as report:
            for number, row in enumerate(files.rows(str(output.path)), start=1):
                if not isinstance(row, dict) or key not in row:
                    raise Failed(f"row {number} of {output.name} has no column {key!r}")
                name = _text(row[key])
                if name in seen:
                    raise Failed(f"the key {row[key]!r} is twice in {output.name}")
                seen.add(name)
                wanted = labelled.get(name)
                if wanted is None:
                    continue  # a row the labelled file does not know
                matched += 1
                for column in (c for c in row if c != key and c in wanted):
                    total[column] = total.get(column, 0) + 1
                    if _text(row[column]) == _text(wanted[column]):
                        right[column] = right.get(column, 0) + 1
                    else:
                        report.write(
                            {
                                "key": row[key],
                                "column": column,
                                "expected": wanted[column],
                                "got": row[column],
                            }
                        )
            missing = [name for name in labelled if name not in seen]
            for name in missing:
                report.write({"key": labelled[name][key], "missing": True})
    except Failed as error:
        return Result.fail(str(error))
    accuracy = {c: round(right.get(c, 0) / total[c], 4) for c in total}
    ctx.log.info("compared", rows=matched, missing=len(missing))
    return Result(
        0,
        outputs={
            "accuracy": accuracy,
            "rows": matched,
            "missing": len(missing),
            "report": File(ctx.workdir / "evaluation.jsonl"),
        },
    )
