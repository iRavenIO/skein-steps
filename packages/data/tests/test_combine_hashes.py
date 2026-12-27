"""Tests of `combine_hashes`, and the whole path: chunks, hashes, combined hash (T5.2)."""

from __future__ import annotations

import hashlib
from typing import Any

MB = 1024 * 1024
FEATURE = """  RUN [Hash piece]
    AS [hashed]
  THEN the hashes {hashed.results} are combined
    AS [combined]

  SCENARIO OUTLINE: Hash piece
    WHEN {piece} is hashed
      AS [h]
    RETURN {h.sha256}

    PER [piece] IN {input.video}
      IN CHUNKS OF 1 MB
      STOP ON FAILURE
"""


def test_combine_hashes_of_a_10_mb_file_chunked_by_1_mb_equals_the_value_computed_directly(
    project: Any,
) -> None:
    block = b"".join(hashlib.sha256(str(k).encode()).digest() for k in range(1024))
    data = (block * (10 * MB // len(block) + 1))[: 10 * MB]
    project.write("data/video.bin", data)
    run = project.run(FEATURE, inputs={"video": "data/video.bin"})
    assert run.status == "passed", run.explain()
    chunks = [hashlib.sha256(data[k : k + MB]).hexdigest() for k in range(0, len(data), MB)]
    assert run.outputs("hashed")["results"] == chunks and len(chunks) == 10
    expected = hashlib.sha256("".join(chunks).encode()).hexdigest()
    assert run.outputs("combined") == {"sha256": expected}
    assert expected != hashlib.sha256(data).hexdigest()  # a hash of the list, not of the file


def test_combine_hashes_depends_on_the_order(project: Any) -> None:
    project.write("data/h.jsonl", '"aa"\n"bb"\n')
    project.write("data/g.jsonl", '"bb"\n"aa"\n')
    body = "".join(
        f"  GIVEN the rows read from data/{name}.jsonl\n    AS [{name}]\n"
        f"  THEN the hashes {{{name}.rows}} are combined\n    AS [c{name}]\n"
        for name in ("h", "g")
    )
    run = project.run(body)
    assert run.status == "passed", run.explain()
    assert run.outputs("ch")["sha256"] == hashlib.sha256(b"aabb").hexdigest()
    assert run.outputs("cg")["sha256"] == hashlib.sha256(b"bbaa").hexdigest()


def test_combine_hashes_a_missing_hash_fails_the_line(project: Any) -> None:
    project.write("data/h.jsonl", '"aa"\nnull\n')
    run = project.run(
        "  GIVEN the rows read from data/h.jsonl\n    AS [h]\n"
        "  THEN the hashes {h.rows} are combined\n    AS [c]\n"
    )
    assert run.status == "failed" and "a hash is missing" in run.explain()
