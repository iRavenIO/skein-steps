"""`GIVEN the document {data:file}`: a file that holds one mapping."""

from typing import Any

from skein import File, Result, given


@given(
    "the document {data:file}",
    params={"data": "The JSON or YAML file that holds one mapping."},
    examples=["GIVEN the document data/settings.yaml"],
    drivers={"files": ["read"]},
    outputs={"document": dict},
)
def read_document(ctx: Any, data: File) -> Result:
    """Give the mapping in a JSON or YAML file. A file that holds a list is for `read_rows`."""
    document = ctx.drivers.files.read(str(data.path))
    if not isinstance(document, dict):
        kind = "a list" if isinstance(document, list) else type(document).__name__
        return Result.fail(f"{data.name} holds {kind}, not a mapping; use the rows of it instead")
    return Result(0, outputs={"document": document})
