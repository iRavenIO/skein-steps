"""What the steps that describe several images share: the images, the prompt and the call."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from skein import File, Result

from skein_steps_ai.prompts import DATA_RULE, IMAGE_RULE, MAX_ANSWER_BYTES, tag

SYSTEM = (
    "You describe a set of images, such as the frames of a video, taken together and in the "
    "order given. Describe what you see plainly and accurately, and say so when something "
    f"cannot be seen clearly. {DATA_RULE} {IMAGE_RULE}"
)
# The model driver exposes no number. This is safe with every provider it has.
MAX_IMAGES = 100
# The line gives the schema, so only its outer form is fixed. Providers refuse an object without
# properties; `field` stands for those of the line.
SCHEMAS: dict[str, dict[str, Any]] = {
    "images": {"type": "object", "properties": {"field": {"type": "string"}}}
}

IMAGES = (
    "The images: a list of files, or a file of JSONL with `path` and optional `time_s` on each "
    "line. An optional doc string says what to describe."
)
CONTEXT = "Text that helps to read the images, for example a transcript."
SCHEMA = "The JSON schema of the answer: a `{config.…}` value or a JSON file from another step."


class _BadInput(Exception):
    pass


def _listed(ctx: Any, images: Any) -> list[tuple[Path, Any]]:
    """Each image with its time, or None."""
    if isinstance(images, list):
        if not all(isinstance(item, File) for item in images):
            raise _BadInput("the images must be files or a file of JSONL")
        return [(Path(item.path), None) for item in images]
    if not isinstance(images, File):
        raise _BadInput("the images must be files or a file of JSONL")
    listing = Path(images.path)
    found = []
    for number, row in enumerate(ctx.drivers.files.rows(str(listing), "jsonl"), 1):
        try:
            # A relative path starts at the folder of the list.
            path = listing.parent / row["path"]
            at = row.get("time_s")
        except (KeyError, TypeError, AttributeError):
            raise _BadInput(f"{listing.name} line {number} is not an object with a path") from None
        found.append((path, at))
    return found


def _request(ctx: Any, limit: int, images: Any, focus: str, context: str) -> tuple[str, list[str]]:
    """The prompt and the paths of the images, after the checks."""
    found = _listed(ctx, images)
    if not found:
        raise _BadInput("there are no images to describe")
    if len(found) > limit:
        raise _BadInput(
            f"{len(found)} images; at most {limit} go in one call. Take fewer frames, "
            "for example with a smaller max_frames"
        )
    for path, _ in found:
        if not path.is_file():
            raise _BadInput(f"the image {path.name} does not exist")
    parts = []
    if context.strip():
        parts.append(tag("context", context.strip()))
    times = [f"{n}: {at} s" for n, (_, at) in enumerate(found, 1) if at is not None]
    if times:
        parts.append(tag("times", ", ".join(times)))
    if focus.strip():
        parts.append(tag("focus", focus.strip()))
        parts.append("Describe what the focus asks for in the images.")
    else:
        parts.append("Describe the images.")
    return "\n".join(parts), [str(path) for path, _ in found]


def text_answer(ctx: Any, limit: int, images: Any, focus: str, context: str) -> Result:
    try:
        prompt, paths = _request(ctx, limit, images, focus, context)
    except _BadInput as error:
        return Result.fail(str(error))
    answer = ctx.drivers.model.complete(prompt, system=SYSTEM, images=paths)
    if len(answer.text.encode("utf-8")) > MAX_ANSWER_BYTES:
        return Result.fail(f"the description is {len(answer.text)} characters; the limit is 64 KiB")
    return Result(0, outputs={"text": answer.text})


def data_answer(ctx: Any, limit: int, images: Any, schema: Any, focus: str, context: str) -> Result:
    try:
        prompt, paths = _request(ctx, limit, images, focus, context)
        if isinstance(schema, File):
            schema = ctx.drivers.files.read(str(schema.path), "json")
    except _BadInput as error:
        return Result.fail(str(error))
    if not isinstance(schema, dict):
        given = "a text (a path is not read here)" if isinstance(schema, str) else "something else"
        return Result.fail(
            "the schema must be a JSON object from {config.…} or a JSON file of another step; "
            f"it is {given}"
        )
    answer = ctx.drivers.model.structured(
        prompt, schema, system=SYSTEM, name="images", images=paths
    )
    if not isinstance(answer.data, dict):
        return Result.fail("the model did not answer with an object")
    return Result(0, outputs={"data": answer.data})
