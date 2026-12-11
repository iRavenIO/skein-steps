"""Tests of `hash_chunk` (T5.2)."""

from __future__ import annotations

import hashlib
from typing import Any

import pytest
from skein import Skein

MB = 1024 * 1024
FEATURE = """  RUN [Hash piece]
    AS [hashed]

  SCENARIO OUTLINE: Hash piece
    WHEN {piece} is hashed
      AS [h]
    RETURN {h.sha256}

    PER [piece] IN {input.video}
      IN CHUNKS OF __SIZE__
      STOP ON FAILURE
"""


def data_of(size: int) -> bytes:
    block = b"".join(hashlib.sha256(str(k).encode()).digest() for k in range(1024))
    return (block * (size // len(block) + 1))[:size]


def run_chunks(project: Any, size: str) -> Any:
    return project.run(FEATURE.replace("__SIZE__", size), inputs={"video": "data/video.bin"})


def test_hash_chunk_each_chunk_is_the_hash_of_its_bytes(project: Any) -> None:
    data = data_of(5 * 1024 + 100)
    project.write("data/video.bin", data)
    run = run_chunks(project, "1 KB")
    assert run.status == "passed", run.explain()
    expected = [hashlib.sha256(data[k : k + 1024]).hexdigest() for k in range(0, len(data), 1024)]
    assert run.outputs("hashed")["results"] == expected
    assert len(expected) == 6  # five whole chunks and a short last one


def test_hash_chunk_at_the_edges_one_byte_one_chunk_and_a_file_of_exactly_n_chunks(
    project: Any,
) -> None:
    for size, count in ((1, 1), (1024, 1), (2048, 2), (2049, 3)):
        data = data_of(size)
        project.write("data/video.bin", data)
        run = run_chunks(project, "1 KB")
        assert run.status == "passed", run.explain()
        assert len(run.outputs("hashed")["results"]) == count
        assert run.outputs("hashed")["results"][0] == hashlib.sha256(data[:1024]).hexdigest()


def test_hash_chunk_the_whole_file_in_one_chunk_equals_its_sha256(project: Any) -> None:
    data = data_of(3 * MB)
    project.write("data/video.bin", data)
    run = run_chunks(project, "4 MB")
    assert run.outputs("hashed")["results"] == [hashlib.sha256(data).hexdigest()]


def test_hash_chunk_reads_a_big_chunk_in_blocks(
    project: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    from skein_steps_data import hash_chunk as module

    monkeypatch.setattr(module, "BLOCK", 1000)  # the step reads 1000 bytes at a time
    data = data_of(5000)
    project.write("data/video.bin", data)
    run = run_chunks(project, "5000 B")
    assert run.outputs("hashed")["results"] == [hashlib.sha256(data).hexdigest()]


def test_hash_chunk_is_safe(project: Any) -> None:
    project.write("data/video.bin", data_of(10))
    path = project.root / "features" / "safe.feature"
    path.write_text("FEATURE: Safe\n\n" + FEATURE.replace("__SIZE__", "1 KB"))
    plan = Skein(project.root).plan(path, {"video": "data/video.bin"})
    assert plan.problems == (), plan.problems
    assert plan.plan is not None and all(line.safe for line in plan.plan.lines)
