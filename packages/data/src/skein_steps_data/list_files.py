"""`GIVEN the files matching {pattern}`."""

from typing import Any

from skein import Result, given


@given(
    "the files matching {pattern}",
    params={"pattern": "A glob, relative to the `root` of the files driver; `**` for any depth."},
    examples=["GIVEN the files matching docs/*.md"],
    drivers={"files": ["list"]},
    outputs={"paths": list},
)
def list_files(ctx: Any, pattern: str) -> Result:
    """Give the sorted paths of the files that match a glob."""
    return Result(0, outputs={"paths": ctx.drivers.files.list(pattern)})
