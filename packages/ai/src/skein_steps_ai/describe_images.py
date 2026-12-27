"""`WHEN the images {images} are described`."""

from __future__ import annotations

from typing import Any

from skein import Result, When

from skein_steps_ai.image_set import IMAGES, MAX_IMAGES, text_answer


class DescribeImages(When):
    """Describe several images together with a model, in one call. The doc string, when there
    is one, says what to describe. At most 100 images."""

    pattern = "the images {images:json} are described"
    params = {"images": IMAGES}
    examples = ["WHEN the images {video.frames} are described"]
    drivers = {"model": ["complete"], "files": ["rows"]}
    outputs = {"text": "required|text"}
    dry_outputs = {"text": "(dry run)"}
    cache = True
    max_images = MAX_IMAGES

    def run(self, ctx: Any, images: Any, text: str = "") -> Result:
        return text_answer(ctx, self.max_images, images, text, "")
