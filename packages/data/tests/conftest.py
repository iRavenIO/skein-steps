"""A project in `tmp_path` that uses `skein-steps-data` with `LocalFiles`, for the tests."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from skein.api import Run
from skein.testing import run_feature


class Project:
    def __init__(self, root: Path) -> None:
        self.root = root
        (root / "features").mkdir(parents=True, exist_ok=True)
        (root / "skein.toml").write_text(
            '[skein]\nfeatures = "features/"\n\n[use]\nsteps = ["skein-steps-data"]\n\n'
            '[drivers.files]\nuse = "skein_drivers_files:LocalFiles"\n'
        )

    def write(self, name: str, content: str | bytes) -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
        return path

    def add_step(self, code: str) -> None:
        """A step of the project itself, in `steps/`, beside the package's."""
        self.write("steps/local.py", code)
        config = self.root / "skein.toml"
        config.write_text(
            config.read_text().replace(
                'steps = ["skein-steps-data"]', 'steps = ["steps/", "skein-steps-data"]'
            )
        )

    def run(self, body: str, drivers: dict[str, Any] | None = None, **options: Any) -> Run:
        path = self.root / "features" / "test.feature"
        path.write_text("FEATURE: Test\n\n" + body)
        return run_feature(path, drivers=drivers, root=self.root, **options)


@pytest.fixture
def project(tmp_path: Path) -> Project:
    return Project(tmp_path / "project")


Make = Callable[[Path], Project]
