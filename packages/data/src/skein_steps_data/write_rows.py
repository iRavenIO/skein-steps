"""`THEN {rows:json} are written to {name}`: a list into a file of the work directory."""

from pathlib import PurePath
from typing import Any

from skein import File, Result, then

from skein_steps_data.failing import Failed


@then(
    "{rows:json} are written to {name}",
    params={
        "rows": "The list to write. Items that are files (the results of an outline whose "
        "passes return files) are written as their rows; a failed pass (null) is skipped.",
        "name": "The name of the file to write, with its extension (csv, tsv, json, jsonl, "
        "yaml or text). A name, not a path.",
    },
    examples=["THEN {triage.results} are written to triaged.jsonl"],
    drivers={"files": ["rows", "write", "writer"]},
    outputs={"file": File, "count": int},
    dry_outputs={"file": File("dry-run"), "count": 0},
)
def write_rows(ctx: Any, rows: list[Any], name: str) -> Result:
    """Write a list to a file in the work directory; the format follows the extension."""
    if not name or name != PurePath(name).name or name in (".", ".."):
        return Result.fail(f"{name!r} is not a file name; give a name, not a path")
    if not isinstance(rows, list):
        return Result.fail(f"expected a list to write, got {type(rows).__name__}")
    target = ctx.workdir / name
    files = ctx.drivers.files
    if not any(isinstance(item, File) for item in rows):
        files.write(str(target), rows)
        return Result(0, outputs={"file": File(target), "count": len(rows)})
    skipped = sum(item is None for item in rows)
    if skipped:
        ctx.log.warning("failed passes skipped", skipped=skipped)
    count = 0
    try:
        with files.writer(str(target)) as out:
            for item in rows:
                if item is None:
                    continue
                if not isinstance(item, File):
                    raise Failed("a list of files may hold only files and nulls")
                for row in files.rows(str(item.path)):
                    out.write(row)
                    count += 1
    except Failed as error:
        return Result.fail(str(error))
    return Result(0, outputs={"file": File(target), "count": count})
