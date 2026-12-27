"""A small exact `vectors` driver for flows/triage-similar.skein, where vec1 cannot be
loaded. It keeps a JSON file and compares with every vector. Use `SqliteVectors` for real data."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from skein_drivers_vectors import Hit, Vectors


class MemoryVectors(Vectors):
    def upsert(
        self,
        db: str,
        collection: str,
        ids: list[str],
        vectors: list[list[float]],
        metadata: list[dict[str, Any]] | None = None,
    ) -> None:
        stored = _load(db)
        rows = stored.setdefault(collection, {})
        for name, vector, fields in zip(ids, vectors, metadata or [{}] * len(ids), strict=True):
            rows[name] = [vector, fields]
        Path(db).write_text(json.dumps(stored), encoding="utf-8")

    def query(
        self,
        db: str,
        collection: str,
        vector: list[float],
        k: int = 5,
        where: dict[str, Any] | None = None,
    ) -> list[Hit]:
        hits = [
            Hit(name, _distance(vector, other), fields)
            for name, (other, fields) in _load(db).get(collection, {}).items()
            if all(key in fields and fields[key] == value for key, value in (where or {}).items())
        ]
        return sorted(hits, key=lambda hit: hit.distance)[:k]


def _load(db: str) -> dict[str, Any]:
    path = Path(db)
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def _distance(a: list[float], b: list[float]) -> float:
    """The cosine distance: 0 for the same direction."""
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    return 1 - dot / (math.hypot(*a) * math.hypot(*b))
