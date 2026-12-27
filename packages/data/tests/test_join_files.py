"""Tests of `join_files` (T5.2)."""

from __future__ import annotations

import json
import tracemalloc
from typing import Any

PARTS = '''from skein import File, Result, then


@then("make the part {n}", outputs={"file": File})
def make_part(ctx, n):
    """Write two rows into a jsonl file; part 2 fails."""
    if n == "2":
        return Result.fail("part 2 is bad")
    path = ctx.workdir / f"part-{n}.jsonl"
    path.write_text("".join(f'{{"n": {n}, "k": {k}}}\\n' for k in range(2)), encoding="utf-8")
    return Result(0, outputs={"file": File(path)})
'''

OUTLINE = """  RUN [Make part]
    AS [parts]
  THEN the files {parts.results} are joined into all.jsonl
    AS [joined]

  SCENARIO OUTLINE: Make part
    THEN make the part {n}
      AS [p]
    RETURN {p.file}

    PER [n] IN {input.numbers}
"""


def join(project: Any, names: list[str], into: str, **options: Any) -> Any:
    return project.run(
        f"  THEN the files {{input.parts}} are joined into {into}\n    AS [j]\n",
        inputs={"parts": names},
        **options,
    )


def text_of(run: Any) -> str:
    assert run.dir is not None
    text: str = (run.dir / run.outputs("j")["output"]["$file"]).read_text(encoding="utf-8")
    return text


def test_join_files_jsonl_in_order(project: Any) -> None:
    project.write("data/a.jsonl", '{"id": 1}\n{"id": 2}\n')
    project.write("data/b.jsonl", '{"id": 3}\n')
    run = join(project, ["data/a.jsonl", "data/b.jsonl"], "all.jsonl")
    assert run.status == "passed", run.explain()
    assert [json.loads(x) for x in text_of(run).splitlines()] == [{"id": 1}, {"id": 2}, {"id": 3}]
    assert run.outputs("j")["count"] == 3


def test_join_files_text_lines(project: Any) -> None:
    project.write("data/a.txt", "one\ntwo\n")
    project.write("data/b.txt", "three")  # no final newline
    run = join(project, ["data/a.txt", "data/b.txt"], "all.txt")
    assert run.status == "passed", run.explain()
    assert text_of(run) == "one\ntwo\nthree\n" and run.outputs("j")["count"] == 3


def test_join_files_csv_has_the_header_once(project: Any) -> None:
    project.write("data/a.csv", "id,text\n1,a\n2,b\n")
    project.write("data/b.csv", "id,text\n3,c\n")
    run = join(project, ["data/a.csv", "data/b.csv"], "all.csv")
    assert run.status == "passed", run.explain()
    assert text_of(run) == "id,text\n1,a\n2,b\n3,c\n"
    tsv = (
        project.write("data/a.tsv", "id\ttext\n1\ta\n"),
        project.write("data/b.tsv", "id\ttext\n2\tb\n"),
    )
    assert tsv
    again = join(project, ["data/a.tsv", "data/b.tsv"], "all.tsv")
    assert text_of(again) == "id\ttext\n1\ta\n2\tb\n"


def test_join_files_json_parts_make_one_array(project: Any) -> None:
    project.write("data/a.json", '[{"id": 1}]')
    project.write("data/b.json", '[{"id": 2}, {"id": 3}]')
    run = join(project, ["data/a.json", "data/b.json"], "all.json")
    assert run.status == "passed", run.explain()
    assert json.loads(text_of(run)) == [{"id": 1}, {"id": 2}, {"id": 3}]


def test_join_files_a_part_with_another_header_fails_naming_it(project: Any) -> None:
    project.write("data/a.csv", "id,text\n1,a\n")
    project.write("data/b.csv", "id,body\n2,b\n")
    run = join(project, ["data/a.csv", "data/b.csv"], "all.csv")
    assert run.status == "failed"
    assert "b.csv has the columns id, body, not id, text like the first part" in run.explain()
    assert run.dir is not None and not list(run.dir.rglob("all.csv"))  # no half-written file


def test_join_files_mixed_formats_and_bad_targets_fail(project: Any) -> None:
    project.write("data/a.csv", "id\n1\n")
    project.write("data/b.jsonl", '{"id": 2}\n')
    mixed = join(project, ["data/a.csv", "data/b.jsonl"], "all.csv")
    assert mixed.status == "failed" and "parts of mixed formats cannot be joined" in mixed.explain()
    wrong = join(project, ["data/b.jsonl"], "all.csv")
    assert wrong.status == "failed" and "b.jsonl is jsonl, but all.csv is csv" in wrong.explain()
    yaml = join(project, ["data/b.jsonl"], "all.yaml")
    assert yaml.status == "failed" and "yaml files cannot be joined" in yaml.explain()
    path = join(project, ["data/b.jsonl"], "../all.jsonl")
    assert path.status == "failed" and "not a file name" in path.explain()


def test_join_files_skips_the_part_of_a_failed_pass_and_warns(project: Any) -> None:
    project.add_step(PARTS)
    run = project.run(OUTLINE, inputs={"numbers": [1, 2, 3]})
    assert run.status == "passed", run.explain()
    assert run.outputs("parts")["failed"] == 1 and run.outputs("joined")["count"] == 4
    assert run.dir is not None
    rows = (run.dir / run.outputs("joined")["output"]["$file"]).read_text().splitlines()
    assert [json.loads(r)["n"] for r in rows] == [1, 1, 3, 3]
    warnings = [r for r in run.log if r["level"] == "warning" and "skipped" in r["message"]]
    assert [w["fields"]["skipped"] for w in warnings] == [1]


def test_join_files_1000_parts_keep_memory_flat(project: Any) -> None:
    names = []
    for k in range(1000):
        names.append(f"data/p{k:04d}.jsonl")
        project.write(names[-1], "".join(f'{{"part": {k}, "row": {r}}}\n' for r in range(20)))
    tracemalloc.start()
    try:
        run = join(project, names, "all.jsonl")
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert run.status == "passed", run.explain()
    assert run.outputs("j")["count"] == 20_000
    assert peak < 30 * 1024 * 1024, f"peak {peak / 1e6:.0f} MB"
    assert text_of(run).count("\n") == 20_000


def test_join_files_a_dry_run_skips_it(project: Any) -> None:
    project.write("data/a.jsonl", '{"id": 1}\n')
    run = join(project, ["data/a.jsonl"], "all.jsonl", dry_run=True)
    assert run.status == "passed", run.explain()
    assert run.outputs("j")["count"] == 0
