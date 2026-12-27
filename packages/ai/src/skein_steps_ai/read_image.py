"""`WHEN {fields:list} are read from the image {image:file}`: named values out of an image."""

from __future__ import annotations

from typing import Any

from skein import File, Result, When

from skein_steps_ai.prompts import (
    DATA_RULE,
    FIELDS_SCHEMAS,
    IMAGE_RULE,
    check_fields,
    fields_schema,
    tag,
)

SYSTEM = (
    "You read values from an image (a receipt, a form, a screenshot, a label). Give one value "
    "for each field, exactly as the image shows it, or an empty text when the image does not "
    f"show it. {DATA_RULE} {IMAGE_RULE}"
)


class ReadImage(When):
    """Read named values from an image with a model."""

    pattern = "{fields:list} are read from the image {image:file}"
    params = {
        "fields": "The names of the values to read, separated by commas.",
        "image": "The image: JPEG, PNG, GIF or WebP.",
    }
    examples = ["WHEN total, date are read from the image data/receipt.jpg"]
    drivers = {"model": ["structured"]}
    schemas = FIELDS_SCHEMAS
    outputs = {"data": dict}
    dry_outputs = {"data": {}}
    cache = True
    SYSTEM = SYSTEM

    def run(self, ctx: Any, fields: list[str], image: File) -> Result:
        problem = check_fields(fields)
        if problem:
            return Result.fail(problem)
        prompt = f"{tag('fields', ', '.join(fields))}\nRead the fields from the image."
        answer = ctx.drivers.model.structured(
            prompt,
            fields_schema(fields),
            system=self.SYSTEM,
            name="extraction",
            images=[str(image.path)],
        )
        if not isinstance(answer.data, dict):
            return Result.fail("the model did not answer with an object")
        return Result(0, outputs={"data": {field: answer.data.get(field, "") for field in fields}})
