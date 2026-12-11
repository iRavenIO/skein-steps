"""`GIVEN the documents {docs:files}`: documents indexed for `retrieve`."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from skein import File, Result, given


@given(
    "the documents {docs:files}",
    params={"docs": "The documents to index: a list of files (Markdown or text)."},
    examples=["GIVEN the documents {found.paths}"],
    drivers={"search": ["build"]},
    outputs={"index": File, "passages": File, "documents": int},
    dry_outputs={
        "index": File("terms.json"),
        "passages": File("passages.jsonl"),
        "documents": 0,
    },
    cache=True,
)
def index_documents(ctx: Any, docs: list[File]) -> Result:
    """Index documents for `retrieve`. The index is a folder of two files; `index` is the file
    `terms.json` and `passages` the other, which the result cache keeps next to it."""
    folder = Path(ctx.drivers.search.build([str(doc.path) for doc in docs], str(ctx.workdir)))
    outputs = {
        "index": File(folder / "terms.json"),
        "passages": File(folder / "passages.jsonl"),
        "documents": len(docs),
    }
    return Result(0, outputs=outputs)
