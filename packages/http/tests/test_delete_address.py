"""Tests of `delete_address`."""

from __future__ import annotations

from typing import Any


def test_an_address_is_deleted_without_a_body(project: Any) -> None:
    service = project.service(delete=None)
    run = project.run("  WHEN a DELETE is sent to /notes/8\n    AS [gone]\n", service)
    assert run.status == "passed", run.explain()
    [(name, given)] = service.calls
    assert name == "delete" and given["path"] == "/notes/8" and given.get("body") is None
    assert run.outputs("gone")["body"] == ""


def test_a_dry_run_deletes_nothing(project: Any) -> None:
    service = project.service()
    run = project.run("  WHEN a DELETE is sent to /notes/8\n", service, dry_run=True)
    assert run.status == "passed", run.explain()
    assert service.calls == []


def test_an_address_is_deleted_with_headers(project: Any) -> None:
    service = project.service(delete=project.whole(None, status=204))
    line = (
        '  WHEN a DELETE is sent to /notes/8\n    """\n    If-Match: v7\n    """\n    AS [gone]\n'
    )
    run = project.run(line, service)
    assert run.status == "passed", run.explain()
    assert service.calls[0][1]["headers"] == {"If-Match": "v7"}
    assert run.outputs("gone")["status"] == 204
