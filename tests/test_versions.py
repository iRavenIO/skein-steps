"""Every package is at its version of interface 1, in its metadata and its module."""

from __future__ import annotations

import importlib
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PACKAGES = {
    "data": "skein_steps_data",
    "ai": "skein_steps_ai",
    "http": "skein_steps_http",
    "email": "skein_steps_email",
    "mcp": "skein_steps_mcp",
    "slack": "skein_steps_slack",
    "jira": "skein_steps_jira",
    "gitlab": "skein_steps_gitlab",
    "github": "skein_steps_github",
}
VERSIONS = {
    "data": "0.4.3",
    "ai": "0.4.3",
    "http": "0.1.2",
    "email": "0.1.2",
    "mcp": "0.1.2",
    "slack": "0.1.2",
    "jira": "0.1.2",
    "gitlab": "0.1.2",
    "github": "0.1.2",
}
# the cores each package works with: from the first of interface 1 to the last before interface 2
CORE = "skein-core>=0.9,<2"
# the first version of each driver with interface 1; the core refuses the ones before
DRIVERS = {
    "data": ["files>=0.3.1"],
    "ai": [
        "decide>=0.1.1",
        "files>=0.3.1",
        "forecast>=0.2.0",
        "model>=0.4.0",
        "search>=0.3.2",
        "vectors>=0.1.1",
    ],
    "http": ["http>=0.1"],
    "email": ["email>=0.1"],
    "mcp": ["mcp>=0.1"],
    "slack": ["slack>=0.1"],
    "jira": ["jira>=0.1"],
    "gitlab": ["gitlab>=0.1"],
    "github": ["github>=0.1"],
}


@pytest.mark.parametrize("folder", list(PACKAGES))
def test_the_version_and_the_interface_of_a_package(folder: str) -> None:
    project = tomllib.loads((ROOT / "packages" / folder / "pyproject.toml").read_text())["project"]
    module = importlib.import_module(PACKAGES[folder])
    assert project["version"] == module.__version__ == VERSIONS[folder]
    assert module.SKEIN_INTERFACE == 1
    assert project["name"] == f"skein-steps-{folder}"
    assert CORE in project["dependencies"]


def test_the_template_is_at_the_same_interface() -> None:
    template = ROOT / "templates" / "package"
    project = tomllib.loads((template / "pyproject.toml").read_text())["project"]
    assert importlib.import_module("skein_steps_example").SKEIN_INTERFACE == 1
    assert CORE in project["dependencies"]


def test_the_lock_file_has_every_package_at_its_version() -> None:
    lock = tomllib.loads((ROOT / "uv.lock").read_text())["package"]
    found = {p["name"]: p["version"] for p in lock if p["name"].startswith("skein-steps-")}
    del found["skein-steps-workspace"]  # the root of the repository, not a package
    assert found == {f"skein-steps-{name}": version for name, version in VERSIONS.items()}


@pytest.mark.parametrize("folder", list(PACKAGES))
def test_the_oldest_driver_that_a_package_accepts_has_interface_1(folder: str) -> None:
    project = tomllib.loads((ROOT / "packages" / folder / "pyproject.toml").read_text())["project"]
    extras = project.get("optional-dependencies", {})
    found = [
        dependency
        for dependency in [
            *project["dependencies"],
            *(d for extra in extras.values() for d in extra),
        ]
        if dependency.startswith("skein-drivers-")
    ]
    assert sorted(found) == [f"skein-drivers-{name},<1" for name in DRIVERS[folder]]


def test_the_lock_file_has_the_core_and_the_drivers_of_these_limits() -> None:
    lock = tomllib.loads((ROOT / "uv.lock").read_text())["package"]
    found = {
        p["name"]: tuple(int(n) for n in p["version"].split(".")) for p in lock if "version" in p
    }
    assert found["skein-core"] >= (0, 10, 0)  # the examples have OTHERWISE
    for limit in {limit for limits in DRIVERS.values() for limit in limits}:
        name, _, version = limit.partition(">=")
        assert found[f"skein-drivers-{name}"] >= tuple(int(n) for n in version.split(".")), name


def test_the_readme_and_the_changelog_agree_about_the_newest_version() -> None:
    """Both name it, and both say that it has no tag, or neither does."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    status = readme.partition("\n## Status\n")[2].partition("\n## ")[0]
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    sections = text.split("\n## ")[1:]
    if sections[0].startswith("Unreleased\n"):
        sections = sections[1:]
    newest, before = sections[0], sections[1:]
    assert f"Version {newest.partition(chr(10))[0]}" in status
    assert ("on main, not tagged" in status) == ("On main, not tagged." in newest)
    assert not [section for section in before if "On main, not tagged." in section]


def test_the_changelog_has_an_entry_for_each_package() -> None:
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    for name in PACKAGES:
        assert f"skein-steps-{name} 0.1.0" in text
    for name in ("skein-steps-data", "skein-steps-ai"):
        assert f"### {name} 0.3.0" in text
    sections = text.split("\n## ")[1:]
    if sections[0].startswith("Unreleased\n"):  # what changed since the newest version
        sections = sections[1:]
    newest, _, _, before = sections[:4]
    assert newest.startswith("0.5.2\n") and before.startswith("0.4.0\n")
    for name, version in VERSIONS.items():
        assert f"### skein-steps-{name} {version}\n" in newest
    assert "### skein-steps-data 0.4.0\n" in before and "### skein-steps-ai 0.4.0\n" in before
    assert "skein-steps-ai 0.2.0" in text and "not released" not in text
    # the only place for it is above the newest version, where `sections` left it out
    assert not [section for section in sections if section.startswith("Unreleased")]
