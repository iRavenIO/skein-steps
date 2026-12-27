"""`WHEN the image {image:file} is labelled as one of {labels:list}`: one label for one image."""

from __future__ import annotations

from typing import Any

from skein import File, Result, When

from skein_steps_ai.prompts import (
    DATA_RULE,
    IMAGE_RULE,
    LABEL_SCHEMAS,
    check_labels,
    label_schema,
    tag,
)

SYSTEM = (
    "You label images. Choose exactly one of the given labels, the one that fits the image "
    f"best, and say why in one short sentence. {DATA_RULE} {IMAGE_RULE}"
)


class LabelImage(When):
    """Label an image as one of a list of labels with a model."""

    pattern = "the image {image:file} is labelled as one of {labels:list}"
    params = {
        "image": "The image: JPEG, PNG, GIF or WebP.",
        "labels": "The labels to choose from, separated by commas.",
    }
    examples = ["WHEN the image data/photo.jpg is labelled as one of damaged, intact"]
    drivers = {"model": ["structured"]}
    schemas = LABEL_SCHEMAS
    outputs = {"label": "required|text", "reason": str}
    dry_outputs = {"label": "(dry run)", "reason": ""}
    cache = True
    SYSTEM = SYSTEM

    def run(self, ctx: Any, image: File, labels: list[str]) -> Result:
        problem = check_labels(labels)
        if problem:
            return Result.fail(problem)
        prompt = f"{tag('labels', ', '.join(labels))}\nWhich label fits the image?"
        answer = ctx.drivers.model.structured(
            prompt,
            label_schema(labels),
            system=self.SYSTEM,
            name="classification",
            images=[str(image.path)],
        )
        label = answer.data.get("label") if isinstance(answer.data, dict) else None
        if label not in labels:
            return Result.fail(f"the model answered {label}, not one of {', '.join(labels)}")
        return Result(0, outputs={"label": label, "reason": str(answer.data.get("reason", ""))})
