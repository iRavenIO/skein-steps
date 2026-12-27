"""Tests of `index_vectors` (T10.7)."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

spec = importlib.util.spec_from_file_location(
    "vector_fakes", Path(__file__).with_name("vector_fakes.py")
)
assert spec is not None and spec.loader is not None
shared: Any = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

INDEX = shared.INDEX
records = shared.records
drivers = shared.drivers
calls = shared.calls


def test_index_vectors_embeds_and_stores_in_batches_with_the_metadata(project: Any) -> None:
    project.write("data/past.jsonl", records(5))
    bound = drivers(project, 2, 2, 1)
    body = INDEX.replace("    AS [past]", '    """\n    2\n    """\n    AS [past]')
    run = project.run(body, drivers=bound)
    assert run.status == "passed", run.explain()
    assert [len(c["texts"]) for c in calls(bound["model"], "embed")] == [2, 2, 1]
    stored = calls(bound["vectors"], "upsert")
    assert [c["ids"] for c in stored] == [["1", "2"], ["3", "4"], ["5"]]
    assert stored[0]["metadata"] == [{"lang": "en"}, {"lang": "en"}]
    assert {c["collection"] for c in stored} == {"tickets"}
    outputs = run.outputs("past")
    assert outputs["count"] == 5 and outputs["collection"] == "tickets"
    assert outputs["db"]["$file"].endswith("vectors.db")
    assert stored[0]["db"].endswith("vectors.db")


def test_index_vectors_the_default_batch_is_64(project: Any) -> None:
    project.write("data/past.jsonl", records(65))
    bound = drivers(project, 64, 1)
    run = project.run(INDEX, drivers=bound)
    assert run.status == "passed", run.explain()
    assert [len(c["texts"]) for c in calls(bound["model"], "embed")] == [64, 1]


def test_index_vectors_reads_a_csv_file(project: Any) -> None:
    project.write("data/past.csv", "id,text,lang\na,one,en\nb,two,de\n")
    bound = drivers(project, 2)
    run = project.run(INDEX.replace("past.jsonl", "past.csv"), drivers=bound)
    assert run.status == "passed", run.explain()
    [stored] = calls(bound["vectors"], "upsert")
    assert stored["ids"] == ["a", "b"] and stored["metadata"] == [{"lang": "en"}, {"lang": "de"}]


def test_index_vectors_bad_rows_fail_naming_the_row(project: Any) -> None:
    good = '{"id": "1", "text": "a"}\n'
    for content, words in (
        (good + "[1]\n", "row 2 is not an object"),
        (good + '{"text": "b"}\n', "row 2 has no id"),
        (good + '{"id": "2", "text": " "}\n', "row 2 has no text"),
        (good + '{"id": "1", "text": "b"}\n', "row 2 has the id '1' again"),
        ("", "there are no items"),
    ):
        project.write("data/past.jsonl", content)
        run = project.run(INDEX, drivers=drivers(project, 1, 1))
        assert run.status == "failed" and words in run.explain(), run.explain()


def test_index_vectors_a_bad_batch_size_fails(project: Any) -> None:
    project.write("data/past.jsonl", records(1))
    body = INDEX.replace("    AS [past]", '    """\n    0\n    """\n    AS [past]')
    run = project.run(body, drivers=drivers(project, 1))
    assert run.status == "failed" and "batch size" in run.explain(), run.explain()


def test_index_vectors_a_changed_file_is_not_taken_from_the_cache(project: Any) -> None:
    project.write("data/past.jsonl", records(1))
    first = drivers(project, 1)
    assert project.cached(INDEX, drivers=first).status == "passed"
    again = drivers(project, 1)
    assert project.cached(INDEX, drivers=again).status == "passed"
    project.write("data/past.jsonl", records(2))
    changed = drivers(project, 2)
    run = project.cached(INDEX, drivers=changed)
    assert run.status == "passed", run.explain()
    assert run.outputs("past")["count"] == 2
