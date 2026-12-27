"""`WHEN the images {images} are described as a schema, with the context`."""

from __future__ import annotations

from typing import Any

from skein import Result, When

from skein_steps_ai.image_set import CONTEXT, IMAGES, MAX_IMAGES, SCHEMA, SCHEMAS, data_answer


class DescribeImagesAsSchemaWithContext(When):
    """Describe several images together with a model, with a text that helps to read them, and
    answer in the shape of a JSON schema."""

    pattern = "the images {images:json} are described as {schema:json} with the context {context}"
    params = {"images": IMAGES, "schema": SCHEMA, "context": CONTEXT}
    examples = [
        "WHEN the images {video.frames} are described as {config.scene_schema} "
        "with the context {speech.text}"
    ]
    drivers = {"model": ["structured"], "files": ["rows", "read"]}
    outputs = {"data": dict}
    dry_outputs = {"data": {}}
    cache = True
    schemas = SCHEMAS
    max_images = MAX_IMAGES

    def run(self, ctx: Any, images: Any, schema: Any, context: str, text: str = "") -> Result:
        return data_answer(ctx, self.max_images, images, schema, text, context)
