"""`WHEN the rows of {data:file} are counted`."""

from typing import Any

from skein import File, Result, when


@when(
    "the rows of {data:file} are counted",
    params={"data": "The list file to count."},
    examples=["WHEN the rows of data/tickets.csv are counted"],
    drivers={"files": ["rows"]},
    outputs={"count": int},
)
def count_rows(ctx: Any, data: File) -> Result:
    """Count the items of a list file by streaming it: memory does not grow with the file."""
    count = sum(1 for _ in ctx.drivers.files.rows(str(data.path)))
    return Result(0, outputs={"count": count})
