"""Tests of `read_github_file`."""

from __future__ import annotations

import base64
from typing import Any

LINE = "  GIVEN the file {input.path} of octo/hello at main\n    AS [page]\n"


def test_read_github_file(project: Any) -> None:
    github = project.github()
    run = project.run(LINE, github, inputs={"path": "docs/README.md"})
    assert run.status == "passed", run.explain()
    [(name, asked)] = github.calls
    assert name == "repos_get_content"
    assert (asked["owner"], asked["repo"], asked["path"], asked["ref"]) == (
        "octo", "hello", "docs/README.md", "main"
    )  # fmt: skip
    assert project.text(run, "page") == "Hello World!\n"
    assert run.outputs("page")["file"]["$file"].endswith("/README.md")


def test_a_file_above_1_mb_comes_as_a_blob(project: Any) -> None:
    """GitHub then leaves the content empty and calls the encoding `none`."""
    data = bytes(range(256))
    large = {"type": "file", "encoding": "none", "content": "", "sha": "abc", "size": 256}
    blob = {"encoding": "base64", "content": base64.encodebytes(data).decode()}
    github = project.github(repos_get_content=large, git_get_blob=blob)
    run = project.run(LINE, github, inputs={"path": "logo.png"})
    assert run.status == "passed", run.explain()
    assert github.calls[1] == (
        "git_get_blob",
        {"owner": "octo", "repo": "hello", "file_sha": "abc"},
    )
    assert (run.dir / run.outputs("page")["file"]["$file"]).read_bytes() == data


def test_a_folder_and_a_submodule_are_no_file(project: Any) -> None:
    for answer in ([{"type": "file", "name": "a"}], {"type": "submodule", "sha": "abc"}):
        github = project.github(repos_get_content=answer)
        run = project.run(LINE, github, inputs={"path": "docs"})
        assert run.status == "failed" and "is no file" in run.explain()


def test_the_file_stays_in_the_work_folder(project: Any) -> None:
    run = project.run(LINE, project.github(), inputs={"path": "docs/.."})
    assert run.status == "passed", run.explain()
    assert run.outputs("page")["file"]["$file"].endswith("/file")
