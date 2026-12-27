"""A project in `tmp_path` that uses `skein-steps-jira` with a fake Jira, for the tests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from skein import Skein
from skein.api import Run
from skein.sdk.driver import Driver
from skein.testing import run_flow
from skein_drivers_jira import ScriptedJira


class Project:
    def __init__(self, root: Path) -> None:
        self.root = root
        (root / "flows").mkdir(parents=True)
        (root / "skein.toml").write_text(
            '[skein]\nflows = "flows/"\n\n[use]\nsteps = ["skein-steps-jira"]\n\n'
            '[drivers.jira]\nuse = "skein_drivers_jira:ScriptedJira"\n'
        )

    def jira(self, **answers: Any) -> Driver:
        """The fake of the driver, with its recorded answers where the test gives none."""
        return ScriptedJira(answers)

    def flow(self, body: str) -> Path:
        path = self.root / "flows" / "test.skein"
        path.write_text("FLOW: Test\n\n" + body)
        return path

    def run(self, body: str, jira: Driver, **options: Any) -> Run:
        return run_flow(self.flow(body), drivers={"jira": jira}, root=self.root, **options)

    def run_again(self, body: str, jira: Driver, inputs: dict[str, Any]) -> Run:
        """A run in the runs folder that every call shares, where the records of ONCE are."""
        engine = Skein(self.root, runs=self.root.parent / "runs")
        return engine.run(self.flow(body), inputs, executor="inline", driver_objects={"jira": jira})

    def rows(self, run: Run, name: str) -> list[Any]:
        """The lines of the file output of a line, each as data."""
        assert run.dir is not None
        path: Path = run.dir / run.outputs(name)["file"]["$file"]
        return [json.loads(line) for line in path.read_text("utf-8").splitlines()]


@pytest.fixture
def project(tmp_path: Path) -> Project:
    return Project(tmp_path / "project")
