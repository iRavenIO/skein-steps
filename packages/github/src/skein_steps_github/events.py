"""What the start steps share: the event that GitHub Actions writes to a file."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PULL_REQUEST = ("pull_request", "pull_request_target")


class NotMeant(Exception):
    """The workflow runs for something else. The text says for what."""


def payload(event: str, event_path: str, wanted: tuple[str, ...], repo: str) -> dict[str, Any]:
    """What GitHub says about the event, when it is one of the wanted ones and in this repository.
    A file that cannot be read is an `OSError` or a `ValueError`."""
    if event not in wanted:
        raise NotMeant(f"the workflow runs for {event or 'no event'}, not for {wanted[0]}")
    found: dict[str, Any] = json.loads(Path(event_path).read_bytes())
    where = (found.get("repository") or {}).get("full_name") or ""
    if where.casefold() != repo.casefold():
        raise NotMeant(f"the event is in {where}, not in {repo}")
    return found
