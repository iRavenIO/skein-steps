"""A project in `tmp_path` that uses `skein-steps-mcp` with a fake server, for the tests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from skein.api import Run
from skein.sdk.driver import Driver
from skein.testing import fake, run_flow
from skein_drivers_mcp import Mcp


class Project:
    def __init__(self, root: Path) -> None:
        self.root = root
        (root / "flows").mkdir(parents=True)
        (root / "fixtures").mkdir()
        (root / "fixtures" / "mcp.yaml").write_text("answers: {}\n")
        (root / "skein.toml").write_text(
            '[skein]\nflows = "flows/"\n\n[use]\nsteps = ["skein-steps-mcp"]\n\n'
            '[drivers.mcp]\nuse = "fake:fixtures/mcp.yaml"\ncontract = "skein_drivers_mcp:Mcp"\n'
        )

    def server(self, **answers: Any) -> Driver:
        """A fake server with an answer for each capability."""
        return fake(Mcp, answers=answers)

    def run(self, body: str, server: Driver, **options: Any) -> Run:
        path = self.root / "flows" / "test.skein"
        path.write_text("FLOW: Test\n\n" + body)
        return run_flow(path, drivers={"mcp": server}, root=self.root, **options)

    def content(self, run: Run, name: str) -> Any:
        """The value in the JSON file that a line gave."""
        assert run.dir is not None
        path: Path = run.dir / run.outputs(name)["file"]["$file"]
        return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture
def project(tmp_path: Path) -> Project:
    return Project(tmp_path / "project")
