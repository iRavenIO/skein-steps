"""`GIVEN the {k:int} items most like {query} from {db:file} in {collection}`: the nearest items
of `index_vectors`."""

from __future__ import annotations

import json
from typing import Any

from skein import File, Result, given


@given(
    "the {k:int} items most like {query} from {db:file} in {collection}",
    params={
        "k": "How many items (1 to 1000).",
        "query": "The text to compare with.",
        "db": "The `db` of `index_vectors`.",
        "collection": "The `collection` of `index_vectors`.",
    },
    examples=["GIVEN the 3 items most like {ticket.text} from {past.db} in {past.collection}"],
    drivers={"model": ["embed"], "vectors": ["query"], "files": ["writer"]},
    rules={"k": "required|int|min:1|max:1000"},
    outputs={"file": File, "ids": list[str], "best": str},
    dry_outputs={"file": File("similar.jsonl"), "ids": [], "best": ""},
    cache=True,
)
def retrieve_similar(
    ctx: Any, k: int, query: str, db: File, collection: str, text: str = ""
) -> Result:
    """Find the items whose meaning is nearest to a text. `file` has one line per item with
    `id`, `distance` and `metadata`, the nearest first; `ids` lists them and `best` is the first
    (empty when nothing matched). The doc string, when there is one, is a JSON object: only
    items whose metadata has these values are kept. The search can be approximate (vec1)."""
    where = None
    if text.strip():
        try:
            where = json.loads(text)
        except ValueError as error:
            return Result.fail(f"the filter in the doc string is not JSON: {error}")
        if not isinstance(where, dict):
            return Result.fail('the filter must be a JSON object, such as {"lang": "en"}')
        for key, value in where.items():
            if isinstance(value, dict | list):
                return Result.fail(
                    f"the filter: {key!r} must be a text, a number, true, false or null"
                )
    if not query.strip():
        return Result.fail("the text to compare with is empty")
    [vector] = ctx.drivers.model.embed([query]).vectors
    hits = ctx.drivers.vectors.query(str(db.path), collection, vector, k, where)
    target = ctx.workdir / "similar.jsonl"
    with ctx.drivers.files.writer(str(target)) as out:
        for hit in hits:
            out.write({"id": hit.id, "distance": hit.distance, "metadata": hit.metadata})
    ids = [hit.id for hit in hits]
    return Result(0, outputs={"file": File(target), "ids": ids, "best": ids[0] if ids else ""})
