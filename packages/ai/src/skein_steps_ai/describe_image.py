"""`WHEN the image {image:file} is described`: a description of an image by a model."""

from __future__ import annotations

from typing import Any

from skein import File, Result, When

from skein_steps_ai.prompts import DATA_RULE, IMAGE_RULE, MAX_ANSWER_BYTES, tag

SYSTEM = (
    "You describe images. Describe what you see plainly and accurately, and say so when "
    f"something cannot be seen clearly. {DATA_RULE} {IMAGE_RULE}"
)
WHOLE = "Describe the image."


class DescribeImage(When):
    """Describe an image with a model. The doc string, when there is one, says what to
    describe; without one the model describes the whole image."""

    pattern = "the image {image:file} is described"
    params = {
        "image": "The image: JPEG, PNG, GIF or WebP. An optional doc string says what to describe."
    }
    examples = ["WHEN the image data/photo.jpg is described"]
    drivers = {"model": ["complete"]}
    outputs = {"description": "required|text"}
    dry_outputs = {"description": "(dry run)"}
    cache = True
    SYSTEM = SYSTEM

    def run(self, ctx: Any, image: File, text: str = "") -> Result:
        prompt = WHOLE
        if text.strip():
            prompt = f"{tag('focus', text.strip())}\nDescribe what the focus asks for in the image."
        answer = ctx.drivers.model.complete(prompt, system=self.SYSTEM, images=[str(image.path)])
        if len(answer.text.encode("utf-8")) > MAX_ANSWER_BYTES:
            return Result.fail(
                f"the description is {len(answer.text)} characters; the limit is 64 KiB"
            )
        return Result(0, outputs={"description": answer.text})
