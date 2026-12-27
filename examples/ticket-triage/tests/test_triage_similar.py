"""flows/triage-similar.skein runs without a key or vec1."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from skein import Skein

EXAMPLE = Path(__file__).parent.parent


def test_each_new_ticket_gets_the_three_most_similar_past_tickets(tmp_path: Path) -> None:
    root = tmp_path / "ticket-triage"
    shutil.copytree(
        EXAMPLE, root, ignore=shutil.ignore_patterns("__pycache__", ".runs", "logs", "tests", "out")
    )
    sys.path.insert(0, str(root))
    try:
        from fixtures.word_model import WordModel  # type: ignore[import-not-found]

        run = Skein(root).run(
            root / "flows" / "triage-similar.skein",
            {"tickets": "data/tickets-small.csv"},
            executor="inline",
            driver_objects={"model": WordModel()},
        )
    finally:
        sys.path.remove(str(root))
    assert run.status == "passed", run.explain()
    assert run.dir is not None
    assert run.outputs("past")["count"] == 8
    [written] = list(run.dir.rglob("neighbours.jsonl"))
    found = [json.loads(line) for line in written.read_text(encoding="utf-8").splitlines()]
    tickets = (root / "data" / "tickets-small.csv").read_text(encoding="utf-8").splitlines()
    assert len(found) == len(tickets) - 1
    assert all(len(ids) == 3 and all(i.startswith("P") for i in ids) for ids in found)
