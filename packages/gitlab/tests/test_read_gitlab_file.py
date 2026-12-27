"""Tests of `read_gitlab_file`."""

from __future__ import annotations

import base64
from typing import Any

LINE = "  GIVEN the file {input.path} of my-group/my-project at main\n    AS [page]\n"


def test_read_gitlab_file(project: Any) -> None:
    gitlab = project.gitlab()
    run = project.run(LINE, gitlab, inputs={"path": "docs/README.md"})
    assert run.status == "passed", run.explain()
    [(name, asked)] = gitlab.calls
    assert name == "get_projects_repository_files_by_file_path"
    assert asked == {"id": "my-group/my-project", "file_path": "docs/README.md", "ref": "main"}
    assert project.text(run, "page") == "Hello World!\n"
    assert run.outputs("page")["file"]["$file"].endswith("/README.md")


def test_read_gitlab_file_keeps_every_byte(project: Any) -> None:
    data = bytes(range(256))
    answer = {"encoding": "base64", "content": base64.b64encode(data).decode()}
    gitlab = project.gitlab(get_projects_repository_files_by_file_path=answer)
    run = project.run(LINE, gitlab, inputs={"path": "logo.png"})
    assert run.status == "passed", run.explain()
    assert (run.dir / run.outputs("page")["file"]["$file"]).read_bytes() == data


def test_the_file_stays_in_the_work_folder(project: Any) -> None:
    run = project.run(LINE, project.gitlab(), inputs={"path": "docs/.."})
    assert run.status == "passed", run.explain()
    assert run.outputs("page")["file"]["$file"].endswith("/file")
