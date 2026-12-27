"""`GIVEN the vectors of {items:file} are indexed in {collection}`: items for
`retrieve_similar`."""

from __future__ import annotations

from collections.abc import Iterable
from itertools import islice
from typing import Any

from skein import File, Result, given

BATCH = 64


class _Bad(Exception):
    pass


@given(
    "the vectors of {items:file} are indexed in {collection}",
    params={
        "items": "A JSONL or CSV file of records with `id`, `text` and any other fields.",
        "collection": "The name of the collection: a letter, then letters, digits and _.",
    },
    examples=["GIVEN the vectors of data/past.jsonl are indexed in tickets"],
    drivers={"model": ["embed"], "vectors": ["upsert"], "files": ["rows"]},
    outputs={"db": File, "collection": str, "count": int},
    dry_outputs={"db": File("vectors.db"), "collection": "", "count": 0},
    cache=True,
)
def index_vectors(ctx: Any, items: File, collection: str, text: str = "") -> Result:
    """Index items for `retrieve_similar`: the `model` driver embeds each `text`, and the
    `vectors` driver keeps the vectors in the SQLite file `db`. The fields other than `id` and
    `text` are kept as metadata. The file is read in batches of 64 texts; the doc string, when
    there is one, is another batch size."""
    size = text.strip() or str(BATCH)
    if not size.isdecimal() or int(size) < 1:
        return Result.fail(f"the batch size in the doc string is {size!r}, not a number above 0")
    return _index(ctx, ctx.drivers.files.rows(str(items.path)), collection, int(size))


def _index(ctx: Any, items: Iterable[Any], collection: str, size: int) -> Result:
    db = ctx.workdir / "vectors.db"
    records = enumerate(items, 1)
    seen: set[str] = set()  # the ids only; the items are not kept
    try:
        while part := [_record(number, item, seen) for number, item in islice(records, size)]:
            ids, texts, metadata = (list(column) for column in zip(*part, strict=True))
            vectors = ctx.drivers.model.embed(texts).vectors
            if len(vectors) != len(texts):
                raise _Bad(f"the model gave {len(vectors)} vectors for {len(texts)} texts")
            ctx.drivers.vectors.upsert(str(db), collection, ids, vectors, metadata)
            ctx.log.debug("items indexed", items=len(seen))
    except _Bad as error:
        return Result.fail(str(error))
    if not seen:
        return Result.fail("there are no items to index")
    ctx.log.info("items indexed", items=len(seen), collection=collection)
    return Result(0, outputs={"db": File(db), "collection": collection, "count": len(seen)})


def _record(number: int, item: Any, seen: set[str]) -> tuple[str, str, dict[str, Any]]:
    if not isinstance(item, dict):
        raise _Bad(f"row {number} is not an object with `id` and `text`")
    given_id, text = item.get("id"), item.get("text")
    if isinstance(given_id, bool) or not isinstance(given_id, str | int) or given_id == "":
        raise _Bad(f"row {number} has no id (a text or a whole number)")
    if not isinstance(text, str) or not text.strip():
        raise _Bad(f"row {number} has no text")
    name = str(given_id)
    if name in seen:
        raise _Bad(f"row {number} has the id {name!r} again")
    seen.add(name)
    return name, text, {key: value for key, value in item.items() if key not in ("id", "text")}
