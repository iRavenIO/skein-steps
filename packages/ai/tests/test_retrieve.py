"""Tests of `retrieve` (T6.2)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from skein import Skein
from skein.testing import fake
from skein_drivers_search import Passage, Search

DOCS = {
    "refunds.md": "# Refunds\n\nA refund is paid within 14 days after we receive the item.\n",
    "shipping.md": "# Shipping\n\nParcels abroad pass through customs and take two weeks.\n",
    "passwords.md": "# Passwords\n\nChoose Forgot password to reset a forgotten password.\n",
    "invoices.md": "# Invoices\n\nDownload an invoice as a PDF from the billing page.\n",
    "warranty.md": "# Warranty\n\nLaptops have a warranty of two years from delivery.\n",
}
INDEX = (
    "  GIVEN the files matching docs/*.md\n    AS [found]\n"
    "  GIVEN the documents {found.paths}\n    AS [docs]\n"
)


def retrieve(question: str, k: int = 2) -> str:
    return INDEX + f"  GIVEN the {k} passages about {question} from {{docs.index}}\n    AS [r]\n"


def text_of(run: Any) -> str:
    assert run.dir is not None
    text: str = (run.dir / run.outputs("r")["file"]["$file"]).read_text(encoding="utf-8")
    return text


def test_retrieve_the_expected_source_is_best_for_three_known_questions(project: Any) -> None:
    for name, text in DOCS.items():
        project.write(f"docs/{name}", text)
    expected = {
        "How long until my refund is paid": "refunds.md",
        "reset a forgotten password": "passwords.md",
        "warranty of a laptop": "warranty.md",
    }
    for question, source in expected.items():
        run = project.run(retrieve(question))
        assert run.status == "passed", run.explain()
        outputs = run.outputs("r")
        assert outputs["best"].endswith(source) and outputs["sources"][0] == outputs["best"]
        assert len(outputs["sources"]) <= 2
        assert f'<passage source="{outputs["best"]}">' in text_of(run)


def test_retrieve_the_file_holds_each_passage_in_order_on_a_fake_search(project: Any) -> None:
    project.write("data/terms.json", "{}")
    hits = [
        Passage("a.md", 0, 5, "first text", 2.0),
        Passage("b.md", 3, 9, "second\ntext", 1.0),
    ]
    search = fake(Search, answers={"query": [h.__dict__ for h in hits]})
    run = project.run(
        "  GIVEN the 2 passages about refunds from data/terms.json\n    AS [r]\n",
        drivers={"search": search},
    )
    assert run.status == "passed", run.explain()
    assert text_of(run) == (
        '<passage source="a.md">\nfirst text\n</passage>\n'
        '<passage source="b.md">\nsecond\ntext\n</passage>\n'
    )
    assert run.outputs("r")["sources"] == ["a.md", "b.md"] and run.outputs("r")["best"] == "a.md"
    [(name, arguments)] = search.calls
    assert name == "query" and arguments["k"] == 2 and arguments["text"] == "refunds"
    assert Path(arguments["index"]) == project.root / "data"  # the folder of the index file


def test_retrieve_nothing_matched_gives_an_empty_file_and_an_empty_best(project: Any) -> None:
    for name, text in DOCS.items():
        project.write(f"docs/{name}", text)
    run = project.run(retrieve("zebra quasar"))
    assert run.status == "passed", run.explain()
    assert run.outputs("r")["sources"] == [] and run.outputs("r")["best"] == ""
    assert text_of(run) == ""


def test_retrieve_k_is_checked_by_the_core_before_the_step_runs(project: Any) -> None:
    project.write("data/terms.json", "{}")
    search = fake(Search, answers={"query": []})
    literal = project.run(
        "  GIVEN the 0 passages about x from data/terms.json\n    AS [r]\n",
        drivers={"search": search},
    )
    assert literal.status == "invalid" and "P031" in literal.explain()  # a literal: at plan time
    for k in (0, 51):
        run = project.run(
            "  GIVEN the {input.k} passages about x from data/terms.json\n    AS [r]\n",
            drivers={"search": search},
            inputs={"k": k},
        )
        assert run.status == "failed" and run.failure is not None
        assert run.failure.reason == "failed"
    assert search.calls == []


def test_retrieve_is_safe_cached_and_skipped_by_a_dry_run(project: Any) -> None:
    for name, text in DOCS.items():
        project.write(f"docs/{name}", text)
    path = project.feature(retrieve("refund"))
    plan = Skein(project.root).plan(path)
    assert plan.problems == () and plan.plan is not None
    assert all(line.safe for line in plan.plan.lines)
    first = project.cached(retrieve("refund"))
    second = project.cached(retrieve("refund"))
    assert first.context is not None and second.context is not None
    assert first.context.metrics["search_queries"] == 1
    assert "search_queries" not in second.context.metrics  # a hit: the query did not run
    new = project.cached(retrieve("warranty"))  # a new question after a cached index
    assert new.status == "passed", new.explain()
    assert new.outputs("r")["best"].endswith("warranty.md")
    dry = project.run(retrieve("refund"), dry_run=True)
    assert dry.outputs("r") == {
        "file": {"$file": "steps/0003-r/files/passages.md", "root": "run"},
        "sources": [],
        "best": "",
    }
