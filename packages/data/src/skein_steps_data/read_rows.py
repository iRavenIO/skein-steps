"""`GIVEN the rows read from {data:file}`: every item of a list file."""

from typing import Any

from skein import File, Result, given


@given(
    "the rows read from {data:file}",
    params={"data": "The CSV, TSV, JSON, JSONL or YAML file to read."},
    examples=["GIVEN the rows read from data/tickets.csv"],
    drivers={"files": ["rows"]},
    outputs={"rows": list},
)
def read_rows(ctx: Any, data: File) -> Result:
    """Give every item of a list file. For small files: the outputs are limited to
    `max_output_bytes`; for large files run an outline over the file."""
    rows = list(ctx.drivers.files.rows(str(data.path)))
    ctx.log.info("rows read", rows=len(rows))
    return Result(0, outputs={"rows": rows})
