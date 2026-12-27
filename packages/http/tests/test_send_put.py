"""Tests of `send_put`."""

from __future__ import annotations

from typing import Any


def test_send_put(project: Any, sending: Any) -> None:
    sending(project, "PUT")
