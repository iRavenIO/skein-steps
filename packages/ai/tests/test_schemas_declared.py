"""Every step that asks for data declares its schemas, and a provider takes them (T10.8)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from skein.registry.package import load_package
from skein.testing import driver_for_test
from skein_drivers_model.anthropic import AnthropicModel

PACKAGE = load_package(Path(__file__).parents[1])
STEPS = [step.definition for step in PACKAGE.steps]
ASKING = [step for step in STEPS if "structured" in dict(step.drivers).get("model", ())]


def test_the_package_has_steps_that_ask_for_data() -> None:
    assert len(ASKING) >= 10


@pytest.mark.parametrize("step", ASKING, ids=lambda step: step.name)
def test_the_schemas_are_declared_and_a_provider_takes_them(step: Any, tmp_path: Path) -> None:
    assert step.schemas
    model = driver_for_test(
        AnthropicModel,
        root=tmp_path,
        settings={"model": "m"},
        environ={"SKEIN_DRIVERS__MODEL__API_KEY": "not-a-key"},
    )
    for name, schema in step.schemas.items():
        model.precheck("structured", {"prompt": "x", "schema": schema, "name": name})
