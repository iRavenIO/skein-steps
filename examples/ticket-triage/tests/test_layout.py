"""The example is a Skein project that uses both step packages (grown in T4.1)."""

import tomllib
from pathlib import Path

EXAMPLE = Path(__file__).parent.parent


def test_the_project_uses_both_packages_and_binds_files() -> None:
    config = tomllib.loads((EXAMPLE / "skein.toml").read_text())
    assert config["use"]["steps"] == ["skein-steps-data", "skein-steps-ai"]
    assert config["drivers"]["files"]["use"] == "skein_drivers_files:LocalFiles"
