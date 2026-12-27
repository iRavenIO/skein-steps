"""A project in `tmp_path` that uses `skein-steps-slack` with a fake Slack, for the tests."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from skein import Skein
from skein.api import Run
from skein.sdk.driver import Driver
from skein.testing import run_flow
from skein_drivers_slack import ScriptedSlack


class Project:
    def __init__(self, root: Path) -> None:
        self.root = root
        (root / "flows").mkdir(parents=True)
        (root / "skein.toml").write_text(
            '[skein]\nflows = "flows/"\n\n[use]\nsteps = ["skein-steps-slack"]\n\n'
            '[drivers.slack]\nuse = "skein_drivers_slack:ScriptedSlack"\n'
        )

    def slack(self, **answers: Any) -> Driver:
        """The fake of the driver, with its recorded answers where the test gives none."""
        return ScriptedSlack(answers)

    def flow(self, body: str) -> Path:
        path = self.root / "flows" / "test.skein"
        path.write_text("FLOW: Test\n\n" + body)
        return path

    def run(self, body: str, slack: Driver, **options: Any) -> Run:
        return run_flow(self.flow(body), drivers={"slack": slack}, root=self.root, **options)

    def run_again(self, body: str, slack: Driver, inputs: dict[str, Any]) -> Run:
        """A run in the runs folder that every call shares, where the records of ONCE are."""
        engine = Skein(self.root, runs=self.root.parent / "runs")
        return engine.run(
            self.flow(body), inputs, executor="inline", driver_objects={"slack": slack}
        )

    def content(self, run: Run, name: str) -> bytes:
        """The bytes of the file output of a line."""
        assert run.dir is not None
        path: Path = run.dir / run.outputs(name)["file"]["$file"]
        return path.read_bytes()


@pytest.fixture
def project(tmp_path: Path) -> Project:
    return Project(tmp_path / "project")
