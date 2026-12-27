"""`WHEN {fields:list} are extracted from {text}`: named values out of a text."""

from __future__ import annotations

from typing import Any

from skein import Result, When

from skein_steps_ai.prompts import DATA_RULE, FIELDS_SCHEMAS, check_fields, fields_schema, tag

SYSTEM = (
    "You extract values from a text. Give one value for each field, exactly as the text says "
    f"it, or an empty text when the text does not say it. {DATA_RULE}"
)


schema = fields_schema  # the name of 0.1.0; the schema now lives in prompts.py


class Extract(When):
    """Extract named values from a text with a model."""

    pattern = "{fields:list} are extracted from {text}"
    params = {
        "fields": "The names of the values to extract, separated by commas.",
        "text": "The text to read.",
    }
    examples = ["WHEN name, date are extracted from {mail.body}"]
    drivers = {"model": ["structured"]}
    schemas = FIELDS_SCHEMAS
    outputs = {"data": dict}
    dry_outputs = {"data": {}}
    cache = True
    SYSTEM = SYSTEM

    def run(self, ctx: Any, fields: list[str], text: str) -> Result:
        problem = check_fields(fields)
        if problem:
            return Result.fail(problem)
        prompt = f"{tag('fields', ', '.join(fields))}\n{tag('text', text)}\nExtract the fields."
        answer = ctx.drivers.model.structured(
            prompt, fields_schema(fields), system=self.SYSTEM, name="extraction"
        )
        if not isinstance(answer.data, dict):
            return Result.fail("the model did not answer with an object")
        return Result(0, outputs={"data": {field: answer.data.get(field, "") for field in fields}})
