"""Both packages are at their version of interface 0, in their metadata and their module: `data`
at 0.1.0, `ai` at 0.2.0 (T9.2)."""

from __future__ import annotations

import importlib
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PACKAGES = {"data": "skein_steps_data", "ai": "skein_steps_ai"}
VERSIONS = {"data": "0.1.0", "ai": "0.2.0"}


@pytest.mark.parametrize("folder", list(PACKAGES))
def test_the_version_and_the_interface_of_a_package(folder: str) -> None:
    project = tomllib.loads((ROOT / "packages" / folder / "pyproject.toml").read_text())["project"]
    module = importlib.import_module(PACKAGES[folder])
    assert project["version"] == module.__version__ == VERSIONS[folder]
    assert module.SKEIN_INTERFACE == 0
    assert project["name"] == f"skein-steps-{folder}"
    assert any(dep.startswith("skein>=0.2.1,<1") for dep in project["dependencies"])


def test_the_lock_file_has_both_packages_at_their_versions() -> None:
    lock = tomllib.loads((ROOT / "uv.lock").read_text())["package"]
    found = {p["name"]: p["version"] for p in lock if p["name"].startswith("skein-steps-")}
    assert found["skein-steps-data"] == VERSIONS["data"]
    assert found["skein-steps-ai"] == VERSIONS["ai"]


def test_the_ai_steps_need_the_model_driver_with_images_and_speech() -> None:
    project = tomllib.loads((ROOT / "packages" / "ai" / "pyproject.toml").read_text())["project"]
    assert "skein-drivers-model>=0.2,<1" in project["dependencies"]


def test_the_changelog_has_an_entry_for_each_package() -> None:
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    for name in ("skein-steps-data", "skein-steps-ai"):
        assert f"{name} 0.1.0" in text
    assert "skein-steps-ai 0.2.0" in text and "## Unreleased" not in text
