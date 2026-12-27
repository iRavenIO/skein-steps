"""Every example line of every step means its step, among those of all packages (no `P001`). A
sentence that several services share is a problem (`P052`) until `WITH` names the service."""

from __future__ import annotations

import importlib
import pkgutil

import pytest
from skein.model.definitions import StepDef
from skein.model.feature import Line, Location, SubLines, With
from skein.model.plan import Problem
from skein.planner.match import match_line
from skein.registry.sources import StepSources
from skein.sdk.loading import collect_steps
from skein_drivers_github import GitHub
from skein_drivers_gitlab import GitLab
from skein_drivers_jira import Jira

import skein_steps_ai
import skein_steps_data
import skein_steps_email
import skein_steps_github
import skein_steps_gitlab
import skein_steps_http
import skein_steps_jira
import skein_steps_mcp
import skein_steps_slack

PACKAGES = (
    skein_steps_data,
    skein_steps_ai,
    skein_steps_http,
    skein_steps_email,
    skein_steps_mcp,
    skein_steps_slack,
    skein_steps_jira,
    skein_steps_gitlab,
    skein_steps_github,
)


# The drivers whose steps share a sentence, and the steps.
SERVICES = {"jira": Jira.contract(), "gitlab": GitLab.contract(), "github": GitHub.contract()}
SHARED = {
    "open_issue",
    "open_gitlab_issue",
    "open_github_issue",
    "read_gitlab_file",
    "read_github_file",
    "search_gitlab_issues",
    "search_github_issues",
}


def definitions() -> dict[str, list[StepDef]]:
    found: dict[str, list[StepDef]] = {}
    for package in PACKAGES:
        steps = found.setdefault(package.__name__, [])
        for module_info in pkgutil.iter_modules(package.__path__):
            module = importlib.import_module(f"{package.__name__}.{module_info.name}")
            steps += [step.to_def() for step in collect_steps(module)]
    return found


SOURCES = StepSources(list(definitions().items()), frozenset(p.__name__ for p in PACKAGES))
STEPS = [step for steps in definitions().values() for step in steps]
EXAMPLES = [(step.id, example) for step in STEPS for example in step.examples]


def test_every_step_has_a_description_params_and_an_example() -> None:
    assert STEPS
    for step in STEPS:
        assert step.description, step.id
        assert step.examples, step.id
        assert all(param.description for param in step.params), step.id


def test_every_step_has_a_name_of_its_own() -> None:
    names = [step.name for step in STEPS]
    assert len(names) == len(set(names))  # each has a page in the wiki


def match(step: StepDef, example: str, *bindings: str) -> StepDef | Problem:
    keyword, _, text = example.partition(" ")
    assert keyword == step.keyword.upper()
    here = Location("x.skein", 1)
    lines = SubLines(withs=tuple(With(f"[{name}]", (name,), here) for name in bindings))
    line = Line(keyword, keyword, step.kind, text, None, lines, (), here)
    return match_line(line, SOURCES, SERVICES)


@pytest.mark.parametrize(("step_id", "example"), EXAMPLES)
def test_an_example_matches_its_step_and_no_other(step_id: str, example: str) -> None:
    owner = next(step for step in STEPS if step.id == step_id)
    found = match(owner, example)
    if owner.name in SHARED:
        assert isinstance(found, Problem) and found.code == "P052"
        found = match(owner, example, *owner.drivers)
    assert isinstance(found, StepDef), found.message  # two steps for one line is `P001`
    assert found.id == step_id
