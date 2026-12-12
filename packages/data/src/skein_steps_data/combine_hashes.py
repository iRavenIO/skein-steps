"""`THEN the hashes {hashes:list} are combined`: one hash for a list of chunk hashes."""

from __future__ import annotations

import hashlib
from typing import Any

from skein import Result, then


@then(
    "the hashes {hashes:list} are combined",
    params={
        "hashes": "The hashes to combine, in order: the results of an outline of `hash_chunk`."
    },
    examples=["THEN the hashes {hashed.results} are combined"],
    outputs={"sha256": str},
)
def combine_hashes(ctx: Any, hashes: list[Any]) -> Result:
    """Give the SHA-256 of the chunk hashes joined in order. It is a hash of the list of chunk
    hashes, not the SHA-256 of the file itself: two files with the same chunks have the same
    combined hash, and a file cut in other chunks has another."""
    if any(not isinstance(item, str) or not item for item in hashes):
        return Result.fail("a hash is missing: a pass of the outline failed")
    return Result(0, outputs={"sha256": hashlib.sha256("".join(hashes).encode()).hexdigest()})
