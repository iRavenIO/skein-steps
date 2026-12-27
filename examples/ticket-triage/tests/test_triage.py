"""The ticket-triage example runs on fakes, and its documented commands work."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from skein import Skein
from skein.testing import fake
from skein_drivers_model import Model

EXAMPLE = Path(__file__).parent.parent
SKEIN = str(Path(sys.executable).parent / "skein")
LABELS = ["bug", "billing", "question"]


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path / "ticket-triage"
    shutil.copytree(
        EXAMPLE, root, ignore=shutil.ignore_patterns("__pycache__", ".runs", "logs", "tests", "out")
    )
    return root


def engine(root: Path) -> Skein:
    return Skein(root, settings={"services.log.level": "debug"})


def run(root: Path, feature: str, inputs: dict[str, Any] | None = None) -> Any:
    return engine(root).run(root / "flows" / f"{feature}.skein", inputs, executor="inline")


def lines(path: Path) -> list[Any]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def answers() -> list[str]:
    """The labels the fake model gives, in the order of the tickets (from its script)."""
    import yaml

    script = yaml.safe_load((EXAMPLE / "fixtures" / "model.yaml").read_text(encoding="utf-8"))
    sequence = script["answers"]["structured"]["$sequence"]
    return [item["data"]["label"] for item in sequence[:-1]]


def right() -> list[str]:
    with (EXAMPLE / "data" / "labels.csv").open(encoding="utf-8") as stream:
        return [row["label"] for row in csv.DictReader(stream)]


def test_the_data_has_24_tickets_eight_per_label_and_two_wrong_answers() -> None:
    with (EXAMPLE / "data" / "tickets.csv").open(encoding="utf-8") as stream:
        tickets = list(csv.DictReader(stream))
    assert len(tickets) == 24 and [t["id"] for t in tickets] == [str(k) for k in range(1, 25)]
    assert {label: right().count(label) for label in LABELS} == {
        "bug": 8,
        "billing": 8,
        "question": 8,
    }
    assert sum(a != b for a, b in zip(answers(), right(), strict=True)) == 2


def test_triage_passes_on_fakes_and_classifies_every_ticket(project: Path) -> None:
    result = run(project, "triage")
    assert result.status == "passed", result.explain()
    assert result.outputs("count") == {"count": 24}
    triage = result.outputs("triage")
    assert triage["rows"] == 24 and result.dir is not None
    rows = lines(result.dir / triage["output"]["$file"])
    assert len(rows) == 24 and all(row["label"] in LABELS for row in rows)
    assert [row["label"] for row in rows] == answers()
    expected = {label: answers().count(label) for label in LABELS}
    assert triage["counts"] == expected and sum(expected.values()) == 24


def test_evaluate_finds_the_two_wrong_labels(project: Path) -> None:
    result = run(project, "triage")
    score = result.outputs("score")
    assert score["accuracy"] == {"label": round(22 / 24, 4)} and score["rows"] == 24
    assert score["missing"] == 0 and result.dir is not None
    differences = lines(result.dir / score["report"]["$file"])
    assert [(d["key"], d["column"], d["expected"], d["got"]) for d in differences] == [
        ("5", "label", "billing", "question"),
        ("17", "label", "billing", "question"),
    ]


def test_the_judge_passes(project: Path) -> None:
    result = run(project, "triage")
    verdict = result.outputs("verdict")
    assert verdict["passed"] is True and 0 <= verdict["score"] <= 1


def test_triage_each_runs_24_passes_and_writes_the_same_labels_in_order(project: Path) -> None:
    result = run(project, "triage-each", {"tickets": "data/tickets.csv"})
    assert result.status == "passed", result.explain()
    outputs = result.outputs("triage")
    assert outputs["failed"] == 0 and outputs["results"] == answers()
    assert result.dir is not None
    written = lines(result.dir / result.outputs("written")["file"]["$file"])
    assert written == answers()
    passes = [r for r in result.log if r.get("event") == "pass.finished"]
    assert len(passes) == 24


def test_the_run_log_is_in_logs_and_has_the_records_of_the_files_driver(project: Path) -> None:
    result = run(project, "triage")
    [logfile] = list((project / "logs" / "triage").glob("*.jsonl"))
    assert logfile.name == f"{result.id}.jsonl"
    records = [json.loads(line) for line in logfile.read_text(encoding="utf-8").splitlines()]
    assert records[0]["event"] == "run.started" and records[-1]["event"] == "run.finished"
    drivers = {r["driver"] for r in records if r.get("driver")}
    # The fake model writes no driver records (a real model driver writes one per call: see
    # skein-drivers, docs/model.md); the files driver does, at debug level.
    assert drivers == {"files"}
    assert {r["fields"]["op"] for r in records if r.get("driver") == "files"} >= {"rows", "writer"}
    assert all(r["fields"].get("capability") != "structured" for r in records if r.get("driver"))


def test_skein_check_finds_no_problem(project: Path) -> None:
    done = subprocess.run(
        [SKEIN, "check"], cwd=project, capture_output=True, text=True, check=False
    )
    assert done.returncode == 0, done.stdout + done.stderr


def test_the_commands_of_the_readme_run_on_fakes(project: Path) -> None:
    done = subprocess.run(
        [SKEIN, "run", "flows/triage.skein"],
        cwd=project,
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    again = subprocess.run(
        [SKEIN, "run", "flows/triage-each.skein", "--input", "tickets=data/tickets.csv"],
        cwd=project,
        capture_output=True,
        text=True,
        check=False,
    )
    assert again.returncode == 0, again.stdout + again.stderr
    assert len(list((project / "logs" / "triage").glob("*.jsonl"))) == 1
    assert len(list((project / "logs" / "triage-each").glob("*.jsonl"))) == 1


def test_the_real_binding_without_a_key_is_refused_naming_the_variable(project: Path) -> None:
    config = project / "skein.toml"
    config.write_text(
        config.read_text(encoding="utf-8")
        .replace(
            'use = "fake:fixtures/model.yaml"', 'use = "skein_drivers_model.openai:OpenAIModel"'
        )
        .replace('contract = "skein_drivers_model:Model"\n', "")
    )
    yaml_file = project / "config" / "drivers" / "model.yaml"
    yaml_file.write_text(yaml_file.read_text(encoding="utf-8").replace("# model:", "model:"))
    env = {"PATH": str(Path(sys.executable).parent), "HOME": str(project)}
    done = subprocess.run(
        [SKEIN, "config", "model"],
        cwd=project,
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert done.returncode == 2, done.stdout + done.stderr
    assert "SKEIN_DRIVERS__MODEL__API_KEY" in done.stdout + done.stderr


def test_the_small_feature_plans_and_its_files_are_the_first_six_tickets(project: Path) -> None:
    plan = engine(project).plan(project / "flows" / "triage-small.skein")
    assert plan.problems == ()
    for name in ("tickets", "labels"):
        small = (project / "data" / f"{name}-small.csv").read_text(encoding="utf-8").splitlines()
        full = (project / "data" / f"{name}.csv").read_text(encoding="utf-8").splitlines()
        assert small == full[:7]


def test_a_dry_run_plans_and_skips_every_line_that_calls_a_model(project: Path) -> None:
    done = subprocess.run(
        [SKEIN, "run", "flows/triage.skein", "--dry-run"],
        cwd=project,
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    assert "dry run" in done.stdout + done.stderr
    model = fake(Model)
    dry = engine(project).run(
        project / "flows" / "triage.skein",
        executor="inline",
        driver_objects={"model": model},
        dry_run=True,
    )
    assert dry.status == "passed" and model.calls == [], dry.explain()
