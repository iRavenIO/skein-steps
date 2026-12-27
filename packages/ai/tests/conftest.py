"""A project in `tmp_path` that uses `skein-steps-ai` with a fake model, for the tests."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from skein import Skein
from skein.api import Run
from skein.sdk.driver import Driver
from skein.testing import fake, run_flow
from skein_drivers_model import Completion, Model, Speech

MODEL = "fake:fixtures/model.yaml"
SPEECH = "fake:fixtures/speech.yaml"


def make_completion(
    data: Any = None, text: str = "", tokens: tuple[int, int] = (10, 3)
) -> dict[str, Any]:
    """A scripted answer of the fake model."""
    import json

    return {
        "text": text or (json.dumps(data) if data is not None else ""),
        "data": data,
        "model": "fake",
        "input_tokens": tokens[0],
        "output_tokens": tokens[1],
        "stop_reason": "stop",
    }


class UncheckedModel(Model):
    """A model that gives an answer without a check against the schema, as a driver of a project
    might. The drivers of `skein-drivers-model` and the core's fake refuse such an answer, so the
    checks of a step are only reached with this one."""

    def __init__(self, answers: list[Any]) -> None:
        self.answers = list(answers)

    def structured(
        self,
        prompt: str,
        schema: dict[str, Any],
        system: str = "",
        name: str = "result",
        max_tokens: int = 0,
        images: list[str] | None = None,
    ) -> Completion:
        return Completion("", self.answers.pop(0), "unchecked", 0, 0, "stop")


class Project:
    def __init__(self, root: Path) -> None:
        self.root = root
        (root / "flows").mkdir(parents=True, exist_ok=True)
        (root / "fixtures").mkdir(exist_ok=True)
        (root / "fixtures" / "model.yaml").write_text("answers: {}\n")
        (root / "skein.toml").write_text(
            '[skein]\nflows = "flows/"\n\n'
            '[use]\nsteps = ["skein-steps-ai", "skein-steps-data"]\n\n'
            f'[drivers.model]\nuse = "{MODEL}"\ncontract = "skein_drivers_model:Model"\n\n'
            '[drivers.files]\nuse = "skein_drivers_files:LocalFiles"\n\n'
            '[drivers.search]\nuse = "skein_drivers_search.local:LocalSearch"\n\n'
            f'[drivers.speech]\nuse = "{SPEECH}"\ncontract = "skein_drivers_model:Speech"\n'
        )
        (root / "fixtures" / "speech.yaml").write_text("answers: {}\n")

    def write(self, name: str, content: str | bytes) -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
        return path

    def model(self, *answers: dict[str, Any], **named: Any) -> Driver:
        """A fake model: successive answers for `structured` (and `complete` by name)."""
        script: dict[str, Any] = {}
        if answers:
            script["structured"] = {"$sequence": list(answers)}
        script.update(named)
        return fake(Model, answers=script)

    def unchecked(self, *answers: Any) -> Driver:
        """A model whose `structured` answers with these values, whatever the schema says."""
        return UncheckedModel(list(answers))

    def speech(self, **answers: Any) -> Driver:
        """A fake speech driver with scripted answers by capability."""
        return fake(Speech, answers=answers)

    def add_step(self, code: str) -> None:
        """A step of the project itself, in `steps/`, before the package's."""
        self.write("steps/local.py", code)
        config = self.root / "skein.toml"
        config.write_text(
            config.read_text().replace(
                'steps = ["skein-steps-ai", "skein-steps-data"]',
                'steps = ["steps/", "skein-steps-ai", "skein-steps-data"]',
            )
        )

    def feature(self, body: str) -> Path:
        path = self.root / "flows" / "test.skein"
        path.write_text("FLOW: Test\n\n" + body)
        return path

    def run(self, body: str, drivers: dict[str, Any] | None = None, **options: Any) -> Run:
        return run_flow(self.feature(body), drivers=drivers, root=self.root, **options)

    def cached(
        self, body: str, drivers: dict[str, Any] | None = None, inputs: dict[str, Any] | None = None
    ) -> Run:
        """Run with the result cache on, in a runs folder that every call shares."""
        engine = Skein(self.root, runs=self.root.parent / "runs")
        return engine.run(
            self.feature(body), inputs, executor="inline", driver_objects=drivers, cache=True
        )


@pytest.fixture
def completion() -> Callable[..., dict[str, Any]]:
    """`completion(data)`: a scripted answer of the fake model."""
    return make_completion


@pytest.fixture
def project(tmp_path: Path) -> Project:
    return Project(tmp_path / "project")
