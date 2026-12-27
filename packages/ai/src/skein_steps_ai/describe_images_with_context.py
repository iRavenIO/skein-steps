"""`WHEN the images {images} are described with the context`."""

from __future__ import annotations

from typing import Any

from skein import Result, When

from skein_steps_ai.image_set import CONTEXT, IMAGES, MAX_IMAGES, text_answer


class DescribeImagesWithContext(When):
    """Describe several images together with a model, with a text that helps to read them."""

    pattern = "the images {images:json} are described with the context {context}"
    params = {"images": IMAGES, "context": CONTEXT}
    examples = ["WHEN the images {video.frames} are described with the context {speech.text}"]
    drivers = {"model": ["complete"], "files": ["rows"]}
    outputs = {"text": "required|text"}
    dry_outputs = {"text": "(dry run)"}
    cache = True
    max_images = MAX_IMAGES

    def run(self, ctx: Any, images: Any, context: str, text: str = "") -> Result:
        return text_answer(ctx, self.max_images, images, text, context)
