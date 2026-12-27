"""A project in `tmp_path` that uses `skein-steps-email` with a fake mail server, for the tests."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from skein import Skein
from skein.api import Run
from skein.sdk.driver import Driver
from skein.testing import fake, run_flow
from skein_drivers_email import Email


class Project:
    def __init__(self, root: Path) -> None:
        self.root = root
        (root / "flows").mkdir(parents=True)
        (root / "fixtures").mkdir()
        (root / "fixtures" / "email.yaml").write_text("answers: {}\n")
        (root / "skein.toml").write_text(
            '[skein]\nflows = "flows/"\n\n[use]\nsteps = ["skein-steps-email"]\n\n'
            '[drivers.email]\nuse = "fake:fixtures/email.yaml"\n'
            'contract = "skein_drivers_email:Email"\n'
        )

    def write(self, name: str, text: str) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def server(self, id: str = "<1@example.com>") -> Driver:
        """A fake server that takes every message and gives it this id."""
        return fake(Email, answers={"send": {"id": id}})

    def flow(self, body: str) -> Path:
        path = self.root / "flows" / "test.skein"
        path.write_text("FLOW: Test\n\n" + body)
        return path

    def run(self, body: str, server: Driver, **options: Any) -> Run:
        return run_flow(self.flow(body), drivers={"email": server}, root=self.root, **options)

    def run_again(self, body: str, server: Driver, inputs: dict[str, Any]) -> Run:
        """A run in the runs folder that every call shares, where the records of ONCE are."""
        engine = Skein(self.root, runs=self.root.parent / "runs")
        return engine.run(
            self.flow(body), inputs, executor="inline", driver_objects={"email": server}
        )


@pytest.fixture
def project(tmp_path: Path) -> Project:
    return Project(tmp_path / "project")
