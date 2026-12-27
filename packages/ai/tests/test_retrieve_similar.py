"""Tests of `retrieve_similar` (T10.7)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from typing import Any

spec = importlib.util.spec_from_file_location(
    "vector_fakes", Path(__file__).with_name("vector_fakes.py")
)
assert spec is not None and spec.loader is not None
shared: Any = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

INDEX = shared.INDEX
FIND = shared.FIND
HITS = shared.HITS
records = shared.records
drivers = shared.drivers
calls = shared.calls


def test_retrieve_similar_embeds_the_text_and_writes_the_hits(project: Any) -> None:
    project.write("data/past.jsonl", records(1))
    bound = drivers(project, 1, 1)
    run = project.run(INDEX + FIND, drivers=bound)
    assert run.status == "passed", run.explain()
    assert calls(bound["model"], "embed")[1]["texts"] == ["cannot log in"]
    [query] = calls(bound["vectors"], "query")
    assert query["k"] == 2 and query["collection"] == "tickets" and query["where"] is None
    assert query["vector"] == [1.0, 0.0] and query["db"].endswith("vectors.db")
    near = run.outputs("near")
    assert near["ids"] == ["7", "3"] and near["best"] == "7"
    written = (run.dir / near["file"]["$file"]).read_text().splitlines()
    assert [json.loads(line) for line in written] == HITS


def test_retrieve_similar_where_is_a_template_in_the_doc_string(project: Any) -> None:
    project.write("data/past.jsonl", records(1))
    bound = drivers(project, 1, 1, hits=[])
    body = INDEX + FIND.replace(
        "    AS [near]", '    """\n    {"lang": "{input.lang}"}\n    """\n    AS [near]'
    )
    run = project.run(body, drivers=bound, inputs={"lang": "de"})
    assert run.status == "passed", run.explain()
    assert calls(bound["vectors"], "query")[0]["where"] == {"lang": "de"}
    near = run.outputs("near")
    assert near["ids"] == [] and near["best"] == ""


def test_retrieve_similar_a_bad_where_fails_before_the_model(project: Any) -> None:
    project.write("data/past.jsonl", records(1))
    for where, words in (("lang=de", "not JSON"), ('["de"]', "JSON object"), ("{}x", "not JSON")):
        bound = drivers(project, 1, 1)
        body = INDEX + FIND.replace(
            "    AS [near]", f'    """\n    {where}\n    """\n    AS [near]'
        )
        run = project.run(body, drivers=bound)
        assert run.status == "failed" and words in run.explain(), run.explain()
        assert len(calls(bound["model"], "embed")) == 1
