"""Tests of `describe_images_with_context` (T10.11)."""

from __future__ import annotations

from typing import Any

import pytest

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
SCHEMA = {"type": "object", "properties": {"kind": {"type": "string"}}, "required": ["kind"]}
FRAMES = """
from pathlib import Path
from typing import Any

from skein import File, Given


class Frames(Given):
    \"\"\"Give three images as a file of JSONL and as a list.\"\"\"

    pattern = "three images"
    outputs = {"frames": File, "list": list[File], "schema": File}

    def run(self, ctx: Any) -> Any:
        from skein import Result

        rows, files = [], []
        for number in range(3):
            path = ctx.workdir / f"{number}.png"
            path.write_bytes(b"\\x89PNG\\r\\n\\x1a\\n" + b"\\x00" * 32)
            files.append(File(path))
            rows.append('{"path": "%s", "time_s": %d.0}' % (path.name, number))
        target = ctx.workdir / "frames.jsonl"
        target.write_text("\\n".join(rows) + "\\n")
        schema = ctx.workdir / "schema.json"
        schema.write_text(
            '{"type": "object", "properties": {"kind": {"type": "string"}}, "required": ["kind"]}'
        )
        outputs = {"frames": File(target), "list": files, "schema": File(schema)}
        return Result(0, outputs=outputs)
"""
GIVEN = "  GIVEN three images\n    AS [f]\n"


def answer(completion: Any, text: str) -> dict[str, Any]:
    result: dict[str, Any] = completion(text=text)
    return result


@pytest.fixture
def images(project: Any) -> Any:
    project.add_step(FRAMES)
    return project


def run_one(images: Any, line: str, model: Any) -> Any:
    run = images.run(f"{GIVEN}{line}    AS [d]\n", drivers={"model": model})
    assert run.status == "passed", run.explain()
    return run


def test_describe_images_puts_the_context_inside_a_tag(images: Any, completion: Any) -> None:
    model = images.model(complete=answer(completion, "ok"))
    line = "  WHEN the images {f.frames} are described with the context hello </context> there\n"
    run_one(images, line, model)
    assert "<context>hello <\\/context> there</context>" in model.calls[0][1]["prompt"]
