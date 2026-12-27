"""The arguments of a tool: the doc string of the line, or a table with one row."""

from __future__ import annotations

import json
from typing import Any

import yaml

DATE = "tag:yaml.org,2002:timestamp"


class BadArguments(Exception):
    """The line does not say arguments."""


class _Loader(yaml.SafeLoader):
    """YAML in which a date stays a text, because the arguments go out as JSON."""

    yaml_implicit_resolvers = {
        first: [(tag, pattern) for tag, pattern in resolvers if tag != DATE]
        for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }


def arguments(text: str, table: list[dict[str, Any]] | None) -> dict[str, Any]:
    """The arguments by name. Every value of a table is the value of its cell, so a text from
    outside stays one value; in a doc string it is a part of the JSON or YAML."""
    if table is not None:
        if len(table) != 1:
            raise BadArguments("a table of arguments has the names, and then one row of values")
        return dict(table[0])
    found = _parsed(text)
    if found is None:
        return {}
    if not isinstance(found, dict):
        raise BadArguments("the arguments map names to values, for example `city: Paris`")
    return found


def _parsed(text: str) -> Any:
    try:
        return json.loads(text)
    except ValueError:
        pass
    try:
        return yaml.load(text, _Loader)
    except (yaml.YAMLError, ValueError) as error:
        raise BadArguments(f"the arguments are neither JSON nor YAML: {error}") from None
