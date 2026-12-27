"""A project in `tmp_path` that uses `skein-steps-http` with a fake service, for the tests."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from skein import Skein
from skein.api import Run
from skein.sdk.driver import Driver
from skein.testing import fake, run_flow
from skein_drivers_http import Http


def _full(answer: Any) -> Any:
    if isinstance(answer, dict):
        if "$raise" in answer or answer.keys() == {"status", "headers", "body"}:
            return answer
        if "$sequence" in answer:
            return {"$sequence": [_full(item) for item in answer["$sequence"]]}
    return {"status": 200, "headers": {}, "body": answer}


class Project:
    def __init__(self, root: Path) -> None:
        self.root = root
        (root / "flows").mkdir(parents=True)
        (root / "fixtures").mkdir()
        (root / "fixtures" / "http.yaml").write_text("answers: {}\n")
        (root / "skein.toml").write_text(
            '[skein]\nflows = "flows/"\n\n[use]\nsteps = ["skein-steps-http"]\n\n'
            '[drivers.http]\nuse = "fake:fixtures/http.yaml"\n'
            'contract = "skein_drivers_http:Http"\n'
        )

    def service(self, **answers: Any) -> Driver:
        """A fake service with an answer for each method: a body, or the answer of `whole`."""
        return fake(Http, answers={name: _full(answer) for name, answer in answers.items()})

    def whole(self, body: Any, status: int = 200, **headers: str) -> dict[str, Any]:
        """An answer with its status and headers, as the driver gives it with `full`."""
        named = {name.replace("_", "-"): value for name, value in headers.items()}
        return {"status": status, "headers": named, "body": body}

    def run(self, body: str, service: Driver, **options: Any) -> Run:
        path = self.root / "flows" / "test.skein"
        path.write_text("FLOW: Test\n\n" + body)
        return run_flow(path, drivers={"http": service}, root=self.root, **options)

    def run_again(self, body: str, service: Driver, inputs: dict[str, Any]) -> Run:
        """A run in the runs folder that every call shares, where the records of ONCE are."""
        path = self.root / "flows" / "test.skein"
        path.write_text("FLOW: Test\n\n" + body)
        engine = Skein(self.root, runs=self.root.parent / "runs")
        return engine.run(path, inputs, executor="inline", driver_objects={"http": service})

    def content(self, run: Run, name: str) -> bytes:
        """The bytes of the file output of a line."""
        assert run.dir is not None
        path: Path = run.dir / run.outputs(name)["file"]["$file"]
        return path.read_bytes()


@pytest.fixture
def project(tmp_path: Path) -> Project:
    return Project(tmp_path / "project")


NOTE = {"text": "Buy bread.", "tags": ["home", None], "count": 2}


def check_sending(project: Project, method: str) -> None:
    """What `{body} is sent with <method> to {url}` does with every kind of body."""
    name = method.lower()
    line = f"  WHEN {{input.note}} is sent with {method} to /notes/8\n    AS [sent]\n"

    created = project.whole({"id": 8}, status=201)
    service = project.service(**{name: created})  # a value goes out as it is
    run = project.run(line, service, inputs={"note": NOTE})
    assert run.status == "passed", run.explain()
    [(called, given)] = service.calls
    assert called == name and (given["path"], given["body"]) == ("/notes/8", NOTE)
    assert given.get("headers") is None
    assert (run.outputs("sent")["status"], run.outputs("sent")["json"]) == (201, {"id": 8})
    assert (run.outputs("sent")["body"], run.outputs("sent")["only_in_file"]) == (
        '{"id": 8}',
        False,
    )
    assert project.content(run, "sent") == b'{"id": 8}'

    service = project.service(**{name: None})  # a text goes out as a text
    run = project.run(f"  WHEN Buy bread. is sent with {method} to /notes\n", service)
    assert run.status == "passed", run.explain()
    assert service.calls[0][1]["body"] == "Buy bread."

    service = project.service(get="a", **{name: None})  # a file is refused before the request
    run = project.run(
        "  GIVEN the response of GET /a\n    AS [a]\n"
        f"  WHEN {{a.file}} is sent with {method} to /b\n",
        service,
    )
    assert run.status == "failed" and "cannot be sent as JSON" in run.explain()
    assert [called for called, _ in service.calls] == ["get"]

    service = project.service()  # a dry run sends nothing
    run = project.run(line, service, inputs={"note": NOTE}, dry_run=True)
    assert run.status == "passed", run.explain()
    assert service.calls == []
    assert (run.outputs("sent")["body"], run.outputs("sent")["only_in_file"]) == ("", False)
    assert (run.outputs("sent")["status"], run.outputs("sent")["json"]) == (200, None)

    service = project.service(**{name: None})  # the doc string holds the headers
    headers = '    """\n    Prefer: return=minimal\n    If-Match: "{input.tag}"\n    """\n'
    first, _, rest = line.partition("\n")
    run = project.run(f"{first}\n{headers}{rest}", service, inputs={"note": NOTE, "tag": "v7"})
    assert run.status == "passed", run.explain()
    [(_, given)] = service.calls
    assert given["headers"] == {"Prefer": "return=minimal", "If-Match": "v7"}
    assert given["body"] == NOTE


def check_made_once(project: Project, method: str) -> None:
    """A request that failed is not made again: it may have reached the service."""
    service = project.service(**{method.lower(): {"$raise": "the connection broke"}})
    run = project.run(f"  WHEN Buy bread. is sent with {method} to /notes\n", service)
    assert run.status == "failed" and "the connection broke" in run.explain()
    assert len(service.calls) == 1


@pytest.fixture
def sending() -> Callable[[Project, str], None]:
    return check_sending


@pytest.fixture
def made_once() -> Callable[[Project, str], None]:
    return check_made_once
