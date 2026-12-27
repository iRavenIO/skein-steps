"""What the tests of `index_vectors` and `retrieve_similar` share (T10.7)."""

from __future__ import annotations

import functools
import json
from pathlib import Path
from typing import Any

from skein.testing import fake
from skein_drivers_model import Model
from skein_drivers_vectors import Vectors

INDEX = "  GIVEN the vectors of data/past.jsonl are indexed in tickets\n    AS [past]\n"
FIND = (
    "  GIVEN the 2 items most like cannot log in from {past.db} in {past.collection}\n"
    "    AS [near]\n"
)
HITS = [
    {"id": "7", "distance": 0.1, "metadata": {"lang": "en"}},
    {"id": "3", "distance": 0.4, "metadata": {}},
]


def records(count: int) -> str:
    return "".join(
        json.dumps({"id": i, "text": f"ticket {i}", "lang": "en"}) + "\n"
        for i in range(1, count + 1)
    )


def embeddings(*sizes: int) -> dict[str, Any]:
    answers = [
        {"vectors": [[1.0, float(i)] for i in range(size)], "model": "fake", "input_tokens": size}
        for size in sizes
    ]
    return {"$sequence": answers}


def drivers(project: Any, *sizes: int, hits: Any = None) -> dict[str, Any]:
    config = project.root / "skein.toml"
    if "[drivers.vectors]" not in config.read_text():
        config.write_text(
            config.read_text() + '\n[drivers.vectors]\nuse = "fake:fixtures/vectors.yaml"\n'
            'contract = "skein_drivers_vectors:Vectors"\n'
        )
        project.write("fixtures/vectors.yaml", "answers: {}\n")
    return {
        "model": fake(Model, answers={"embed": embeddings(*sizes)}),
        "vectors": vectors_fake(HITS if hits is None else hits),
    }


def vectors_fake(hits: Any) -> Any:
    """The core's fake, which also leaves a file where `upsert` would make the database."""
    driver = fake(Vectors, answers={"upsert": None, "query": hits})
    kind: Any = type(driver)
    scripted = kind.upsert

    @functools.wraps(scripted)
    def upsert(self: Any, db: str, *args: Any, **kwargs: Any) -> None:
        scripted(self, db, *args, **kwargs)
        Path(db).touch()

    kind.upsert = upsert
    return driver


def calls(driver: Any, name: str) -> list[dict[str, Any]]:
    return [arguments for called, arguments in driver.calls if called == name]
