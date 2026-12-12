"""Every example line of every step matches exactly one step of both packages (no `P001`)."""

from __future__ import annotations

import importlib
import pkgutil

import pytest
from skein.model.definitions import StepDef
from skein.sdk.loading import collect_steps
from skein.sdk.patterns import compile_pattern

import skein_steps_ai
import skein_steps_data


def definitions() -> list[StepDef]:
    found: list[StepDef] = []
    for package in (skein_steps_data, skein_steps_ai):
        for module_info in pkgutil.iter_modules(package.__path__):
            module = importlib.import_module(f"{package.__name__}.{module_info.name}")
            found += [step.to_def() for step in collect_steps(module)]
    return found


STEPS = definitions()
EXAMPLES = [(step.id, example) for step in STEPS for example in step.examples]


def test_every_step_has_a_description_params_and_an_example() -> None:
    assert STEPS
    for step in STEPS:
        assert step.description, step.id
        assert step.examples, step.id
        assert all(param.description for param in step.params), step.id


@pytest.mark.parametrize(("step_id", "example"), EXAMPLES)
def test_an_example_matches_its_step_and_no_other(step_id: str, example: str) -> None:
    keyword, _, text = example.partition(" ")
    owner = next(step for step in STEPS if step.id == step_id)
    assert keyword == owner.keyword.upper()
    matching = [step.id for step in STEPS if compile_pattern(step.pattern).match(text)]
    assert matching == [step_id]
