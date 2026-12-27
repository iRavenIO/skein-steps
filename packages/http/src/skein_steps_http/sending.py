"""Shared code: the headers of a line, and the request."""

from __future__ import annotations

import json
from typing import Any

import yaml
from skein import Result

from skein_steps_http.answers import answered

URL = "A path below the `base_url` of the binding, or a whole address."
PARAMS = {
    "body": "What to send, as JSON: a value such as `{input.note}`, or a text. A text is sent as "
    "a JSON text, also when it looks like JSON. A file cannot be sent.",
    "url": URL,
}


class BadHeaders(Exception):
    """The doc string does not say headers."""


def request(ctx: Any, method: str, url: str, text: str, **body: Any) -> Result:
    """Make the request with the capability of this name. `text` is the doc string: the headers."""
    try:
        headers = headers_of(text)
    except BadHeaders as error:
        return Result.fail(str(error))
    call = getattr(ctx.drivers.http, method)
    return answered(ctx, call(url, headers=headers, full=True, **body))


def send(ctx: Any, method: str, body: Any, url: str, text: str) -> Result:
    """The same with a body."""
    try:
        json.dumps(body, allow_nan=False)
    except (TypeError, ValueError) as error:
        return Result.fail(f"the body cannot be sent as JSON: {error}")
    return request(ctx, method, url, text, body=body)


def headers_of(text: str) -> dict[str, str] | None:
    """The headers of a doc string, as YAML. Every value stays the text that is written, so `true`,
    `1.10` and a date go out as they are."""
    if not text.strip():
        return None
    try:
        found = yaml.load(text, yaml.BaseLoader)  # it makes only texts, lists and mappings
    except yaml.YAMLError as error:
        # Without the line itself, which may hold a key.
        problem = getattr(error, "problem", None) or "it cannot be read"
        raise BadHeaders(f"the headers are not YAML: {problem}") from None
    if not isinstance(found, dict):
        raise BadHeaders("the doc string maps headers to values, for example `Accept: text/csv`")
    for name, value in found.items():
        if not isinstance(name, str) or not isinstance(value, str):
            raise BadHeaders(f"the header {name} needs one text as its value")
    return found
