"""`GIVEN an index of the files matching {pattern}`: a long list of paths that stays out of
the run's context."""

from __future__ import annotations

from typing import Any

from skein import File, Result, Rows, given


@given(
    "an index of the files matching {pattern}",
    params={"pattern": "A glob, relative to the `root` of the files driver; `**` for any depth."},
    examples=["GIVEN an index of the files matching data/scans/**/*.png"],
    drivers={"files": ["list", "write", "index"]},
    outputs={"rows": Rows, "count": int},
    dry_outputs={
        "rows": Rows(
            source="files.txt",
            index=File("files.txt.idx"),
            count=0,
            format="text",
            size=0,
            mtime_ns=0,
            sha256="",
        ),
        "count": 0,
    },
)
def index_files(ctx: Any, pattern: str) -> Result:
    """List the files that match a glob, write their sorted paths one per line, and give the
    index of that list: a list of 100 000 files never enters the context, and an outline over
    `{<name>.rows}` gets one path per pass."""
    files = ctx.drivers.files
    paths = files.list(pattern)
    listing = ctx.workdir / "files.txt"
    files.write(str(listing), paths, "text")
    found = files.index(str(listing), str(ctx.workdir / "index"), "text")
    ctx.log.info("files indexed", count=len(paths))
    rows = Rows.from_json({"$type": "Rows", **found})
    return Result(0, outputs={"rows": rows, "count": rows.count})
