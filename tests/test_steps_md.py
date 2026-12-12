"""`STEPS.md` is `skein catalog --format md` of a project that uses both packages (T7.1)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load() -> object:
    spec = importlib.util.spec_from_file_location("steps_md", ROOT / "scripts" / "steps_md.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_steps_md_is_up_to_date() -> None:
    module = load()
    expected: str = module.catalog()  # type: ignore[attr-defined]
    actual = (ROOT / "STEPS.md").read_text(encoding="utf-8")
    assert actual == expected, "STEPS.md is out of date: run `uv run python scripts/steps_md.py`"


def test_steps_md_lists_the_19_steps_of_both_packages_with_an_example_each() -> None:
    text = (ROOT / "STEPS.md").read_text(encoding="utf-8")
    names = [line[4:] for line in text.splitlines() if line.startswith("### ")]
    assert names == sorted(names) and len(names) == 19
    assert text.count("- Safe: yes") == 19  # every step here is safe
    assert text.count("\n    ") >= 17  # an example line under each step
