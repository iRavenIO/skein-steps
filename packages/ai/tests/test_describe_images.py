"""Tests of `describe_images` (T10.11)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from skein_steps_ai.describe_images import DescribeImages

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


@pytest.mark.parametrize("source", ["{f.frames}", "{f.list}"])
def test_describe_images_sends_every_image_in_one_call(
    images: Any, completion: Any, source: str
) -> None:
    model = images.model(complete=answer(completion, "Three frames."))
    line = f'  WHEN the images {source} are described\n    """\n    The colours.\n    """\n'
    run = run_one(images, line, model)
    assert run.outputs("d")["text"] == "Three frames."
    [(name, sent)] = model.calls
    assert name == "complete"
    assert [Path(path).name for path in sent["images"]] == ["0.png", "1.png", "2.png"]
    assert "<focus>The colours.</focus>" in sent["prompt"]
    if source == "{f.frames}":
        assert "2.0" in sent["prompt"]


def test_describe_images_too_many_images_names_the_limit(
    images: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(DescribeImages, "max_images", 2)
    model = images.model()
    run = images.run(
        f"{GIVEN}  WHEN the images {{f.frames}} are described\n    AS [d]\n",
        drivers={"model": model},
    )
    assert run.status == "failed"
    assert "3 images; at most 2" in run.explain() and "max_frames" in run.explain()
    assert model.calls == []


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("", "no images"),
        ("not json\n", "line 1"),
        ('{"time_s": 1}\n', "line 1"),
        ('{"path": "missing.png"}\n', "missing.png"),
    ],
)
def test_describe_images_a_bad_list_fails_before_the_model(
    project: Any, content: str, message: str
) -> None:
    project.write("data/frames.jsonl", content)
    project.add_step(
        "from skein import File, Given, Result\n\n\n"
        "class Listed(Given):\n"
        '    """Give a list."""\n\n'
        '    pattern = "the list {name:file}"\n'
        '    outputs = {"frames": File}\n\n'
        "    def run(self, ctx, name):\n"
        '        target = ctx.workdir / "frames.jsonl"\n'
        "        target.write_bytes(name.path.read_bytes())\n"
        '        return Result(0, outputs={"frames": File(target)})\n'
    )
    model = project.model()
    run = project.run(
        "  GIVEN the list data/frames.jsonl\n    AS [f]\n"
        "  WHEN the images {f.frames} are described\n    AS [d]\n",
        drivers={"model": model},
    )
    assert run.status == "failed" and message in run.explain()
    assert model.calls == []
