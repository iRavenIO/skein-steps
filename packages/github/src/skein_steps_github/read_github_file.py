"""`GIVEN the file {path} of {repo} at {ref}`: read a file of a repository."""

from __future__ import annotations

import base64
from pathlib import PurePosixPath
from typing import Any

from skein import File, Result, given

from skein_steps_github.values import REPO, REPO_RULE, names


@given(
    "the file {path} of {repo} at {ref}",
    params={
        "path": "The path of the file in the repository.",
        "repo": REPO,
        "ref": "A branch, a tag or a commit.",
    },
    examples=["GIVEN the file docs/index.md of octo/hello at main"],
    drivers={"github": ["repos_get_content", "git_get_blob"]},
    rules={"path": "required", "repo": REPO_RULE, "ref": "required"},
    outputs={"file": File},
)
def read_github_file(ctx: Any, path: str, repo: str, ref: str) -> Result:
    """Read a file from a repository of GitHub, byte for byte."""
    github = ctx.drivers.github
    answer = github.repos_get_content(*names(repo), path, ref=ref)
    if not isinstance(answer, dict) or answer.get("type") != "file":  # a list is a folder
        return Result.fail(f"{path} is no file in {repo} at {ref}")
    if answer.get("encoding") != "base64":  # above 1 MB GitHub leaves the content out
        answer = github.git_get_blob(*names(repo), answer["sha"])
    name = PurePosixPath(path).name
    target = ctx.workdir / (name if name not in ("", "..") else "file")
    target.write_bytes(base64.b64decode(answer["content"]))
    return Result(0, outputs={"file": File(target)})
