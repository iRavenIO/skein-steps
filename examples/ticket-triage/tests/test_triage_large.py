"""The large feature: 20 000 rows, 40 passes of 500, crash and resume (T5.5)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import pytest
from skein import Skein
from skein.sdk.fakes import fake
from skein.storage.journal import Journal
from skein_drivers_model import Model

EXAMPLE = Path(__file__).parent.parent
ROWS = 20_000
ANSWER = {
    "text": '{"label": "bug", "reason": "x"}',
    "data": {"label": "bug", "reason": "x"},
    "model": "fake",
    "input_tokens": 5,
    "output_tokens": 2,
    "stop_reason": "stop",
}


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path / "ticket-triage"
    shutil.copytree(
        EXAMPLE, root, ignore=shutil.ignore_patterns("__pycache__", ".runs", "logs", "tests", "out")
    )
    # The result cache is on by default and would hide whether a resume asks the model again.
    config = root / "skein.toml"
    config.write_text(
        config.read_text().replace(
            'features = "features/"', 'features = "features/"\ncache = false'
        )
    )
    with (root / "data" / "big.csv").open("w", encoding="utf-8") as out:
        out.write("id,text\n")
        for k in range(ROWS):
            out.write(f"{k},ticket number {k} says something\n")
    return root


def model() -> Any:
    return fake(Model, answers={"structured": ANSWER})


def engine(root: Path) -> Skein:
    return Skein(root, runs=root.parent / "runs", settings={"services.log.level": "info"})


def start(root: Path, driver: Any) -> Any:
    feature = root / "features" / "triage-large.feature"
    inputs = {"tickets": "data/big.csv"}
    return engine(root).run(feature, inputs, executor="inline", driver_objects={"model": driver})


def joined(run: Any) -> bytes:
    data: bytes = (run.dir / run.outputs("joined")["output"]["$file"]).read_bytes()
    return data


def cut_after(run: Any, finished: int) -> None:
    """Keep the journal up to the `finished`-th finished attempt, as if the engine stopped
    there; the job folders of what ran later go too."""
    every = list(Journal(run.dir / "journal.jsonl").read())
    seen, keep = 0, len(every)
    for position, record in enumerate(every):
        if record["type"] == "attempt.finished":
            seen += 1
            if seen == finished:
                keep = position + 1
                break
    for record in every[keep:]:
        if record["type"] == "attempt.started":
            shutil.rmtree(run.dir / record["job"]["options"]["logdir"], ignore_errors=True)
    (run.dir / "journal.jsonl").write_text("".join(json.dumps(r) + "\n" for r in every[:keep]))
    assert keep < len(every)


def test_forty_passes_classify_20_000_rows_and_the_parts_are_joined(project: Path) -> None:
    driver = model()
    run = start(project, driver)
    assert run.status == "passed", run.explain()
    triage = run.outputs("triage")
    assert len(triage["results"]) == 40 and triage["failed"] == 0
    assert run.outputs("joined")["count"] == ROWS
    rows = [json.loads(line) for line in joined(run).decode().splitlines()]
    assert len(rows) == ROWS and [r["id"] for r in rows] == [str(k) for k in range(ROWS)]
    assert all(r["label"] == "bug" for r in rows)
    assert len(driver.calls) == ROWS


def test_the_run_log_has_one_pass_record_per_pass(project: Path) -> None:
    run = start(project, model())
    [logfile] = list((project / "logs" / "triage-large").glob("*.jsonl"))
    records = [json.loads(line) for line in logfile.read_text(encoding="utf-8").splitlines()]
    passes = [r for r in records if r.get("event") == "pass.finished"]
    assert len(passes) == 40 and run.status == "passed"
    assert [r["fields"]["pass"] for r in passes] == list(range(1, 41))
    assert {r["fields"]["status"] for r in passes} == {"passed"}


def test_a_crash_after_pass_17_and_a_resume_give_the_same_output_without_asking_again(
    project: Path,
) -> None:
    first = start(project, model())
    assert first.status == "passed", first.explain()
    expected = joined(first)
    assert first.dir is not None and first.id is not None
    cut_after(first, finished=18)  # the job that indexes the CSV, then passes 1 to 17
    again_model = model()
    resumed = engine(project).resume(
        first.id, executor="inline", driver_objects={"model": again_model}
    )
    assert resumed.status == "passed", resumed.explain()
    assert joined(resumed) == expected
    assert len(again_model.calls) == (40 - 17) * 500  # passes 18 to 40 only
    asked = {c[1]["prompt"].split("ticket number ")[1].split(" ")[0] for c in again_model.calls}
    assert min(map(int, asked)) == 17 * 500  # no row of passes 1 to 17
