"""Grounded answers: six tickets answered from the help pages, and the cache (T6.3)."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from skein import Skein

EXAMPLE = Path(__file__).parent.parent
SKEIN = str(Path(sys.executable).parent / "skein")
INPUTS = {"tickets": "data/tickets.csv"}
SAMPLED = [1, 8, 12, 13, 15, 16]  # sorted(random.Random(0).sample(range(24), 6)), docs/20


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path / "ticket-triage"
    shutil.copytree(
        EXAMPLE, root, ignore=shutil.ignore_patterns("__pycache__", ".runs", "logs", "tests", "out")
    )
    return root


def engine(root: Path) -> Skein:
    return Skein(
        root,
        runs=root.parent / "runs",
        drivers={"model": "fake:fixtures/model-answer.yaml"},
        settings={"services.log.level": "debug"},
    )


def run(root: Path) -> Any:
    return engine(root).run(root / "features" / "answer.feature", INPUTS, executor="inline")


def driver_calls(result: Any, driver: str, op: str) -> int:
    return len([r for r in result.log if r.get("driver") == driver and r["fields"].get("op") == op])


def test_the_run_passes_on_fakes_and_answers_six_tickets(project: Path) -> None:
    result = run(project)
    assert result.status == "passed", result.explain()
    answers = result.outputs("answers")["results"]
    assert len(answers) == 6 and result.outputs("answers")["failed"] == 0
    assert answers[0].startswith("A second charge in the same month")
    passes = [r for r in result.log if r.get("event") == "pass.finished"]
    assert len(passes) == 6 and {p["fields"]["status"] for p in passes} == {"passed"}


def test_answers_jsonl_has_the_six_answers(project: Path) -> None:
    result = run(project)
    assert result.dir is not None
    written = result.dir / result.outputs("written")["file"]["$file"]
    assert written.name == "answers.jsonl"
    assert [json.loads(line) for line in written.read_text().splitlines()] == result.outputs(
        "answers"
    )["results"]
    assert result.outputs("written")["count"] == 6


def test_the_same_six_tickets_are_chosen_on_two_runs(project: Path) -> None:
    first, second = run(project), run(project)
    for result in (first, second):
        items = [r["fields"]["item"] for r in result.log if r.get("event") == "pass.finished"]
        assert items == SAMPLED
    assert first.outputs("answers")["results"] == second.outputs("answers")["results"]


def test_the_index_is_built_once_and_each_ticket_is_looked_up_in_it(project: Path) -> None:
    result = run(project)
    assert driver_calls(result, "search", "build") == 1
    assert driver_calls(result, "search", "query") == 6
    assert result.context is not None
    assert result.context.metrics["search_passages_indexed"] >= 6
    assert result.context.metrics["search_queries"] == 6


def test_a_second_run_calls_neither_search_nor_the_model(project: Path) -> None:
    first = run(project)
    assert first.status == "passed" and first.context is not None
    assert first.context.metrics["search_queries"] == 6
    second = run(project)
    assert second.status == "passed", second.explain()
    assert (
        driver_calls(second, "search", "build") == 0
        and driver_calls(second, "search", "query") == 0
    )
    assert second.context is not None
    assert "search_queries" not in second.context.metrics
    assert "search_passages_indexed" not in second.context.metrics
    assert second.outputs("answers")["results"] == first.outputs("answers")["results"]
    cacheable = ("index_documents", "retrieve", "write_answer", "judge")
    finished = [
        r
        for r in second.log
        if r.get("event") == "step.finished"
        and any(name in str(r.get("step_id")) for name in cacheable)
    ]
    assert len(finished) == 1 + 6 * 3  # the index, then three lines in each of six passes
    assert all(r["fields"].get("cached") is True for r in finished)


def test_skein_check_finds_no_problem_with_the_new_feature_too(project: Path) -> None:
    done = subprocess.run(
        [SKEIN, "check"], cwd=project, capture_output=True, text=True, check=False
    )
    assert done.returncode == 0, done.stdout + done.stderr


def test_the_help_pages_are_two_per_label(project: Path) -> None:
    pages = sorted((project / "docs").glob("*.md"))
    assert len(pages) == 6
    assert all(page.read_text(encoding="utf-8").startswith("# ") for page in pages)
