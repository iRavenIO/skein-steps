"""`THEN the files {parts:files} are joined into {name}`: many part files, one file."""

from __future__ import annotations

from pathlib import Path, PurePath
from typing import Any

from skein import File, Result, then

from skein_steps_data.failing import Failed

_FORMATS = {
    ".csv": "csv",
    ".tsv": "tsv",
    ".jsonl": "jsonl",
    ".ndjson": "jsonl",
    ".json": "json",
    ".txt": "text",
    ".md": "text",
    ".log": "text",
}


def format_of(name: str) -> str:
    """The format of a file by its extension (`yaml` cannot be joined: it has no writer)."""
    suffix = PurePath(name).suffix.lower()
    if suffix in (".yaml", ".yml"):
        return "yaml"
    return _FORMATS.get(suffix, "text")


@then(
    "the files {parts:files} are joined into {name}",
    params={
        "parts": "The files to join, in order: for example the results of an outline whose "
        "passes return files. A failed pass (null) is skipped.",
        "name": "The name of the file to write, not a path. Its extension is the format of "
        "the parts.",
    },
    examples=["THEN the files {triage.results} are joined into triaged.jsonl"],
    drivers={"files": ["rows", "writer"]},
    outputs={"output": File, "count": int},
    dry_outputs={"output": File("joined"), "count": 0},
)
def join_files(ctx: Any, parts: list[File | None], name: str) -> Result:
    """Stream the parts, in order, into one file in the work directory: jsonl and text line
    by line; csv and tsv with the header of the first part written once (a part with another
    header fails); json as one array. All parts and the name must have one format."""
    if not name or name != PurePath(name).name or name in (".", ".."):
        return Result.fail(f"{name!r} is not a file name; give a name, not a path")
    kind = format_of(name)
    if kind == "yaml":
        return Result.fail("yaml files cannot be joined: use json, jsonl, csv, tsv or text")
    present = [part for part in parts if part is not None]
    if len(present) != len(parts):
        ctx.log.warning("failed passes skipped", skipped=len(parts) - len(present))
    for part in present:
        if format_of(part.name) != kind:
            return Result.fail(
                f"{part.name} is {format_of(part.name)}, but {name} is {kind}: "
                "parts of mixed formats cannot be joined"
            )
    files = ctx.drivers.files
    header: list[str] | None = None
    count = 0
    target = Path(ctx.workdir) / name
    try:
        with files.writer(str(target)) as out:
            for part in present:
                first = True
                for row in files.rows(str(part.path)):
                    if kind in ("csv", "tsv") and first:
                        columns = list(row)
                        if header is None:
                            header = columns
                        elif columns != header:
                            raise Failed(
                                f"{part.name} has the columns {', '.join(columns)}, not "
                                f"{', '.join(header)} like the first part"
                            )
                    first = False
                    out.write(row)
                    count += 1
    except Failed as error:
        return Result.fail(str(error))
    return Result(0, outputs={"output": File(target), "count": count})
