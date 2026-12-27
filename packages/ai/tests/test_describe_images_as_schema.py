"""Tests of `describe_images_as_schema` (T10.11)."""

from __future__ import annotations

from typing import Any

import pytest
from skein_drivers_model import Model

from skein_steps_ai.describe_images_as_schema import DescribeImagesAsSchema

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


@pytest.mark.parametrize("source", ["{config.schema}", "{f.schema}"])
def test_describe_images_with_a_schema_gives_data(
    images: Any, completion: Any, source: str
) -> None:
    config = images.root / "skein.toml"
    config.write_text(
        config.read_text()
        + '\n[config.schema]\ntype = "object"\nrequired = ["kind"]\n'
        + '[config.schema.properties.kind]\ntype = "string"\n'
    )
    model = images.model(completion({"kind": "advert"}))
    run = run_one(images, f"  WHEN the images {{f.frames}} are described as {source}\n", model)
    assert run.outputs("d")["data"] == {"kind": "advert"}
    [(name, sent)] = model.calls
    assert name == "structured" and sent["schema"] == SCHEMA and len(sent["images"]) == 3


def test_describe_images_the_declared_schema_passes_the_contract() -> None:
    [(name, schema)] = DescribeImagesAsSchema.schemas.items()
    Model().precheck("structured", {"schema": schema, "name": name})


def test_describe_images_with_the_path_of_a_schema_says_that_it_is_not_read(images: Any) -> None:
    text = f"{GIVEN}  WHEN the images {{f.frames}} are described as {{input.schema}}\n    AS [d]\n"
    run = images.run(text, inputs={"schema": "s.json"}, drivers={"model": images.model({})})
    assert "a path is not read here" in run.failure.message
