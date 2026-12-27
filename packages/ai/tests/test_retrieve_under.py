"""Tests of `retrieve_under` (T10.3)."""

from __future__ import annotations

from typing import Any

import pytest
from skein.testing import fake
from skein_drivers_search import Passage, Search

HIT = Passage("docs/billing/refunds.md", 0, 5, "A refund takes 14 days.", 2.0).__dict__


def line(under: str) -> str:
    return f"  GIVEN the 2 passages about refunds under {under} from data/terms.json\n    AS [r]\n"


@pytest.mark.parametrize(
    ("under", "sent"),
    [
        ("docs/billing/", ["docs/billing/"]),
        ("docs/billing/, docs/legal/", ["docs/billing/", "docs/legal/"]),
        ("docs/{input.team}/", ["docs/billing/"]),
    ],
)
def test_the_folders_reach_the_driver(project: Any, under: str, sent: list[str]) -> None:
    project.write("data/terms.json", "{}")
    search = fake(Search, answers={"query": [HIT]})
    inputs = {"team": "billing"} if "input" in under else None
    run = project.run(line(under), drivers={"search": search}, inputs=inputs)
    assert run.status == "passed", run.explain()
    [(_, arguments)] = search.calls
    assert arguments["under"] == sent and arguments["text"] == "refunds" and arguments["k"] == 2
    assert run.outputs("r")["best"] == "docs/billing/refunds.md"


def test_nothing_under_the_folder_gives_an_empty_file(project: Any) -> None:
    project.write("docs/billing/refunds.md", "# Refunds\n\nA refund takes 14 days.\n")
    index = (
        "  GIVEN the files matching docs/**/*.md\n    AS [found]\n"
        "  GIVEN the documents {found.paths}\n    AS [docs]\n"
        "  GIVEN the 2 passages about refund under %s from {docs.index}\n    AS [r]\n"
    )
    some = project.run(index % "docs/billing/")
    assert some.outputs("r")["best"].endswith("refunds.md"), some.explain()
    none = project.run(index % "docs/legal/")
    assert none.status == "passed", none.explain()
    outputs = none.outputs("r")
    assert outputs["sources"] == [] and outputs["best"] == ""
    assert (none.dir / outputs["file"]["$file"]).read_text() == ""


def test_no_folder_fails(project: Any) -> None:
    project.write("data/terms.json", "{}")
    run = project.run(line("{input.team}"), inputs={"team": " , "})
    assert run.status == "failed" and "names no folder" in run.explain()
