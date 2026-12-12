"""Tests of `read_document` (T2.1)."""

from __future__ import annotations

from typing import Any

import pytest
from skein import Skein
from skein.testing import fake
from skein_drivers_files import Files

CSV = "id,text\n1,a\n2,é\n3,c\n"


def test_read_document_on_a_fake_files(project: Any) -> None:
    project.write("data/d.json", "{}")
    files = fake(Files, {"read": {"a": 1}})
    run = project.run("  GIVEN the document data/d.json\n    AS [d]\n", drivers={"files": files})
    assert run.outputs("d")["document"] == {"a": 1}


def test_read_document_of_a_mapping_and_of_a_list(project: Any) -> None:
    project.write("data/d.yaml", "name: demo\nitems: [1, 2]\n")
    project.write("data/l.json", "[1, 2]")
    ok = project.run("  GIVEN the document data/d.yaml\n    AS [d]\n")
    assert ok.outputs("d")["document"] == {"name": "demo", "items": [1, 2]}
    bad = project.run("  GIVEN the document data/l.json\n    AS [d]\n")
    assert bad.status == "failed" and "holds a list, not a mapping" in bad.explain()


@pytest.mark.parametrize(
    "line",
    [
        "GIVEN the rows read from data/t.csv",
        "GIVEN the document data/t.csv",
        "WHEN the rows of data/t.csv are counted",
        "GIVEN the files matching data/*",
    ],
)
def test_every_step_here_is_safe(project: Any, line: str) -> None:
    project.write("data/t.csv", CSV)
    path = project.root / "features" / "safe.feature"
    path.write_text(f"FEATURE: Safe\n\n  {line}\n")
    plan = Skein(project.root).plan(path)
    assert plan.problems == () and plan.plan is not None
    assert [step.safe for step in plan.plan.lines] == [True]
