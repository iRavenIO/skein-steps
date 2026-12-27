"""Tests of `send_patch`."""

from __future__ import annotations

from typing import Any


def test_send_patch(project: Any, sending: Any) -> None:
    sending(project, "PATCH")


def test_a_failed_send_patch_is_not_made_again(project: Any, made_once: Any) -> None:
    made_once(project, "PATCH")
