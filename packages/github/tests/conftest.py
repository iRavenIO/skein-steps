"""A project in `tmp_path` that uses `skein-steps-github` with a fake GitHub, for the tests."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path
from typing import Any

import pytest
from skein import Skein
from skein.api import Run
from skein.sdk.driver import Driver
from skein.testing import run_flow
from skein_drivers_github import ScriptedGitHub

# A flow needs a line after its START.
NEXT = "  GIVEN the open pull requests of octo/hello\n"


class Project:
    def __init__(self, root: Path) -> None:
        self.root = root
        (root / "flows").mkdir(parents=True)
        (root / "skein.toml").write_text(
            '[skein]\nflows = "flows/"\n\n[use]\nsteps = ["skein-steps-github"]\n\n'
            '[drivers.github]\nuse = "skein_drivers_github:ScriptedGitHub"\n'
        )

    def github(self, **answers: Any) -> Driver:
        """The fake of the driver, with its recorded answers where the test gives none."""
        return ScriptedGitHub(answers)

    def flow(self, body: str) -> Path:
        path = self.root / "flows" / "test.skein"
        path.write_text("FLOW: Test\n\n" + body)
        return path

    def run(self, body: str, github: Driver, **options: Any) -> Run:
        return run_flow(self.flow(body), drivers={"github": github}, root=self.root, **options)

    def run_again(self, body: str, github: Driver, inputs: dict[str, Any]) -> Run:
        """A run in the runs folder that every call shares, where the records of ONCE are."""
        engine = Skein(self.root, runs=self.root.parent / "runs")
        return engine.run(
            self.flow(body), inputs, executor="inline", driver_objects={"github": github}
        )

    def start(self, monkeypatch: pytest.MonkeyPatch, line: str, name: str, event: Any) -> Run:
        """A run whose inputs come from the variables of a workflow, by the table `[inputs.env]`
        that the README of the package gives. GitHub writes the event to a file."""
        readme = (Path(__file__).parent.parent / "README.md").read_text()
        [table] = [part for part in readme.split("```toml\n") if part.startswith("[inputs.env]")]
        table = table.partition("```")[0]
        assert set(tomllib.loads(table)["inputs"]["env"].values()) == {
            "GITHUB_EVENT_NAME",
            "GITHUB_EVENT_PATH",
        }
        path = self.root.parent / "event.json"
        path.write_text(json.dumps(event))
        monkeypatch.setenv("GITHUB_EVENT_NAME", name)
        monkeypatch.setenv("GITHUB_EVENT_PATH", str(path))
        toml = self.root / "skein.toml"
        toml.write_text(toml.read_text() + "\n" + table)
        return self.run_again(line + NEXT, self.github(), {})

    def text(self, run: Run, name: str) -> str:
        """The text of the file output of a line."""
        assert run.dir is not None
        path: Path = run.dir / run.outputs(name)["file"]["$file"]
        return path.read_bytes().decode()

    def rows(self, run: Run, name: str) -> list[Any]:
        """The lines of the file output of a line, each as data."""
        return [json.loads(line) for line in self.text(run, name).splitlines()]


@pytest.fixture
def project(tmp_path: Path) -> Project:
    return Project(tmp_path / "project")
