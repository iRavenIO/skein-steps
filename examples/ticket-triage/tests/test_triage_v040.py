"""flows/triage-v040.skein runs without a key, and each new flow does its part (T10.4)."""

from __future__ import annotations

import importlib
import json
import shutil
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from skein import Skein
from skein.sdk.driver import DriverError
from skein.testing import fake
from skein_drivers_decide import Decide

EXAMPLE = Path(__file__).parent.parent
SKEIN = str(Path(sys.executable).parent / "skein")
FEATURE = "flows/triage-v040.skein"
TICKETS = "data/tickets-v040.csv"


@pytest.fixture
def root(tmp_path: Path) -> Iterator[Path]:
    folder = tmp_path / "ticket-triage"
    ignored = shutil.ignore_patterns("__pycache__", ".runs", "logs", "tests", "out")
    shutil.copytree(EXAMPLE, folder, ignore=ignored)
    sys.path.insert(0, str(folder))
    yield folder
    sys.path.remove(str(folder))


def rule_model(failing: str, name: str) -> Any:
    """The model of the example that fails the question `name` for a prompt with `failing`."""
    base: Any = importlib.import_module("fixtures.rule_model").RuleModel

    class Failing(base):  # type: ignore[misc]
        config = base.Config(model="failing")

        def structured(self, prompt: str, schema: Any, **kwargs: Any) -> Any:
            if kwargs.get("name") == name and failing in prompt:
                raise DriverError("the service refused the text", kind="invalid_request")
            return super().structured(prompt, schema, **kwargs)

    return Failing()


def run(root: Path, **drivers: Any) -> Any:
    engine = Skein(root)
    inputs = {"tickets": TICKETS}
    return engine.run(root / FEATURE, inputs, executor="inline", driver_objects=drivers)


def rows(run: Any) -> dict[str, dict[str, Any]]:
    path = run.dir / run.outputs("rows")["file"]["$file"]
    listed = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    return {row["id"]: row for row in listed}


def test_the_documented_command_and_the_export(root: Path, tmp_path: Path) -> None:
    def skein(*words: str) -> subprocess.CompletedProcess[str]:
        command = [SKEIN, *words]
        return subprocess.run(command, cwd=root, capture_output=True, text=True, check=False)

    done = skein("run", FEATURE, "--input", f"tickets={TICKETS}")
    assert done.returncode == 0, done.stdout + done.stderr
    out = tmp_path / "result"
    assert skein("export", "last", str(out)).returncode == 0
    assert sorted(path.name for path in out.iterdir()) == ["report.md", "rows.jsonl"]
    found = [json.loads(line) for line in (out / "rows.jsonl").read_text().splitlines()]
    assert [row["id"] for row in found] == [str(number) for number in range(1, 11)]
    status = {row["id"]: row["status"] for row in found if row["status"] != "replied"}
    assert status == {"5": "escalated", "6": "refused", "7": "escalated"}
    # An answer comes from the folder of the ticket's company only.
    assert found[1]["response"].startswith("Acme pays") and found[1]["area"] == "finance"
    assert found[2]["response"].startswith("Globex pays")
    assert "- replied: 7" in (out / "report.md").read_text()
    settings = skein("config", "model_smart").stdout
    assert "rules-smart" in settings


def test_a_classification_that_fails_is_escalated(root: Path) -> None:
    done = run(root, model_fast=rule_model("Paid twice", "classification"))
    assert done.status == "passed", done.explain()
    assert done.exit_status == 0  # the pass returned a safe row, so it did not fail
    found = rows(done)
    assert found["3"]["status"] == "escalated" and len(found) == 10


def test_a_failed_pass_within_the_allowance(root: Path) -> None:
    done = run(root, model_smart=rule_model("How do I change", "answer"))
    assert done.status == "passed", done.explain()
    assert done.exit_status == 5  # passed, with one failed pass
    found = rows(done)
    assert "4" not in found and len(found) == 9


def test_a_decision_model_takes_over_the_classification(root: Path) -> None:
    probs = {"bug": 0.1, "billing": 0.8, "question": 0.1}
    answer = {"answer": "billing", "probs": probs, "confidence": 0.8, "calibrated": True}
    decide = fake(Decide, answers={"decide": {"label": answer}})
    done = run(root, decide=decide)
    assert done.status == "passed", done.explain()
    [(_, sent), *_] = decide.calls
    assert sent["questions"]["label"]["criteria"]["billing"] == "money, an invoice or a card"
    found = rows(done)
    assert found["1"]["label"] == "billing"
    # The label of ticket 5 is sure now, but no help page fits it.
    assert found["5"]["status"] == "escalated"
