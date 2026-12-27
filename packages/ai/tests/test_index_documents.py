"""Tests of `index_documents`."""

from __future__ import annotations

from typing import Any

from skein import Skein
from skein.testing import fake
from skein_drivers_search import Search

DOCS = {
    "refunds.md": "# Refunds\n\nA refund is paid within 14 days after we receive the item.\n",
    "shipping.md": "# Shipping\n\nParcels abroad pass through customs and take two weeks.\n",
    "passwords.md": "# Passwords\n\nChoose Forgot password to reset a forgotten password.\n",
    "invoices.md": "# Invoices\n\nDownload an invoice as a PDF from the billing page.\n",
    "warranty.md": "# Warranty\n\nLaptops have a warranty of two years from delivery.\n",
}
LINE = (
    "  GIVEN the files matching docs/*.md\n    AS [found]\n"
    "  GIVEN the documents {found.paths}\n    AS [docs]\n"
)


def write_docs(project: Any) -> None:
    for name, text in DOCS.items():
        project.write(f"docs/{name}", text)


def test_index_documents_gives_the_index_the_other_file_and_the_count(project: Any) -> None:
    write_docs(project)
    run = project.run(LINE)
    assert run.status == "passed", run.explain()
    docs = run.outputs("docs")
    assert docs["documents"] == 5 and run.dir is not None
    index = run.dir / docs["index"]["$file"]
    assert docs["index"]["root"] == "run" and index.name == "terms.json" and index.is_file()
    assert (run.dir / docs["passages"]["$file"]).parent == index.parent  # side by side
    assert (index.parent / "passages.jsonl").is_file()


def test_index_documents_on_a_fake_search_passes_the_paths_to_build(project: Any) -> None:
    write_docs(project)
    search = fake(Search, answers={"build": "elsewhere"})
    run = project.run(LINE, drivers={"search": search})
    assert run.status == "failed" and "must exist" in run.explain()  # the fake built nothing
    [(name, arguments)] = search.calls
    assert name == "build" and len(arguments["paths"]) == 5
    assert arguments["paths"][0].endswith("docs/invoices.md")  # sorted by the files driver
    assert arguments["out_dir"].endswith("/files")  # the work directory of the step


def test_index_documents_a_second_run_with_the_cache_does_not_call_build(project: Any) -> None:
    write_docs(project)
    first = project.cached(LINE)
    second = project.cached(LINE)
    assert first.status == second.status == "passed"
    assert first.context is not None and second.context is not None
    assert first.context.metrics["search_passages_indexed"] == 5
    assert "search_passages_indexed" not in second.context.metrics  # the step did not run
    assert second.outputs("docs")["documents"] == 5
    assert second.dir is not None
    kept = second.dir / second.outputs("docs")["index"]["$file"]
    assert (kept.parent / "passages.jsonl").is_file()  # a cache hit brings both files back


def test_index_documents_is_safe_and_a_dry_run_skips_it(project: Any) -> None:
    write_docs(project)
    path = project.feature(LINE)
    plan = Skein(project.root).plan(path)
    assert plan.problems == () and plan.plan is not None
    assert all(line.safe for line in plan.plan.lines)
    dry = project.run(LINE, dry_run=True)
    assert dry.status == "passed", dry.explain()
    assert dry.outputs("docs")["documents"] == 0
