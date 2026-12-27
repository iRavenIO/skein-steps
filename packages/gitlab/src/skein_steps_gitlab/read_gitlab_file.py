"""`GIVEN the file {path} of {project} at {ref}`: read a file of a repository."""

from __future__ import annotations

import base64
from pathlib import PurePosixPath
from typing import Any

from skein import File, Result, given

from skein_steps_gitlab.values import PROJECT


@given(
    "the file {path} of {project} at {ref}",
    params={
        "path": "The path of the file in the repository.",
        "project": PROJECT,
        "ref": "A branch, a tag or a commit.",
    },
    examples=["GIVEN the file docs/index.md of my-group/my-project at main"],
    drivers={"gitlab": ["get_projects_repository_files_by_file_path"]},
    rules={"path": "required", "project": "required", "ref": "required"},
    outputs={"file": File},
)
def read_gitlab_file(ctx: Any, path: str, project: str, ref: str) -> Result:
    """Read a file from a repository of GitLab, byte for byte."""
    answer = ctx.drivers.gitlab.get_projects_repository_files_by_file_path(project, path, ref)
    name = PurePosixPath(path).name
    target = ctx.workdir / (name if name not in ("", "..") else "file")
    target.write_bytes(base64.b64decode(answer["content"]))
    return Result(0, outputs={"file": File(target)})
