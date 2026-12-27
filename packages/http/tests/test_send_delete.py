"""Tests of `send_delete`."""

from __future__ import annotations

from typing import Any


def test_send_delete(project: Any, sending: Any) -> None:
    sending(project, "DELETE")
