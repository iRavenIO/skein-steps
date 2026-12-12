"""`WHEN {piece:chunk} is hashed`: the SHA-256 of one chunk of a file."""

from __future__ import annotations

import hashlib
from typing import Any

from skein import Chunk, Result, when

BLOCK = 8 * 1024 * 1024  # bytes read at a time: a 64 MB chunk is never held whole


@when(
    "{piece:chunk} is hashed",
    params={"piece": "The chunk to hash: the item of an outline with `IN CHUNKS OF`."},
    examples=["WHEN {piece} is hashed"],
    drivers={"files": ["read_range"]},
    outputs={"sha256": str},
)
def hash_chunk(ctx: Any, piece: Chunk) -> Result:
    """Give the SHA-256 (hex) of the bytes of a chunk, read in blocks."""
    digest = hashlib.sha256()
    data = piece.to_json()
    for start in range(piece.start, piece.stop, BLOCK):
        block = {**data, "start": start, "stop": min(start + BLOCK, piece.stop)}
        digest.update(ctx.drivers.files.read_range(block))
    return Result(0, outputs={"sha256": digest.hexdigest()})
