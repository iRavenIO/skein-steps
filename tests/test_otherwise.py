"""The sample of `docs/steps.md`, "What is done instead", does what the page says (T14.2)."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from skein.api import Run
from skein.testing import run_flow

PAGE = Path(__file__).parent.parent / "docs" / "steps.md"
TOML = """\
[use]
steps = ["skein-steps-data"]

[drivers.files]
use = "skein_drivers_files:LocalFiles"
"""


@pytest.fixture
def flow(tmp_path: Path) -> Path:
    """The sample in a project that has only the rates of yesterday."""
    section = PAGE.read_text(encoding="utf-8").partition("\n### What is done instead\n")[2]
    found = re.search(r"```skein\n(.*?)^```$", section, re.S | re.M)
    assert found is not None
    (tmp_path / "skein.toml").write_text(TOML)
    (tmp_path / "rates-yesterday.csv").write_text("code,rate\nEUR,1.0\n")
    path = tmp_path / "rates.skein"
    path.write_text(found.group(1))
    return path


def written(run: Run) -> list[dict[str, str]]:
    assert run.status == "passed" and run.dir is not None, run.explain()
    path = run.dir / run.outputs("list")["file"]["$file"]
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_the_line_itself_is_used_when_it_passes(flow: Path) -> None:
    (flow.parent / "rates-today.csv").write_text("code,rate\nEUR,1.1\n")
    run = run_flow(flow, root=flow.parent)
    assert written(run) == [{"code": "EUR", "rate": "1.1"}] and run.settled == []


def test_a_missing_file_is_replaced_and_the_run_says_so(flow: Path) -> None:
    run = run_flow(flow, root=flow.parent)
    assert written(run) == [{"code": "EUR", "rate": "1.0"}] and run.exit_status == 0
    [settled] = run.settled
    assert (settled["key"], settled["status"]) == ("rates", "otherwise")


def test_a_failure_of_both_fails_the_run(flow: Path) -> None:
    (flow.parent / "rates-yesterday.csv").unlink()
    run = run_flow(flow, root=flow.parent)
    assert run.status == "failed" and "rates-today.csv" in run.explain()
