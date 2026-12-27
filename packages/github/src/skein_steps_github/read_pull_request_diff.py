"""`GIVEN the diff of the pull request {id} of {repo}`: read what it changes."""

from __future__ import annotations

import json
from typing import Any

from skein import File, Result, given

from skein_steps_github.values import NUMBER, NUMBER_RULE, REPO, REPO_RULE, names

MOST = 3000  # GitHub gives no more files, and does not say that there are more


@given(
    "the diff of the pull request {id} of {repo}",
    params={"id": NUMBER, "repo": REPO},
    examples=["GIVEN the diff of the pull request 12 of octo/hello"],
    drivers={"github": ["pulls_list_files"]},
    rules={"id": NUMBER_RULE, "repo": REPO_RULE},
    outputs={"file": File, "count": int, "left_out": list[str]},
)
def read_pull_request_diff(ctx: Any, id: int, repo: str) -> Result:
    """Read the changes of a pull request of GitHub, as a file in the form of `git diff`.
    `left_out` names the files whose changes GitHub does not give: too large, or not a text."""
    changes = ctx.drivers.github.pulls_list_files(*names(repo), id)
    if len(changes) >= MOST:
        return Result.fail(f"the pull request changes {MOST} files or more; GitHub gives no more")
    target = ctx.workdir / "pull_request.diff"
    with target.open("wb") as file:
        for change in changes:
            file.write(_patch(change).encode("utf-8", "backslashreplace"))
    left_out = [change["filename"] for change in changes if _is_left_out(change)]
    outputs = {"file": File(target), "count": len(changes), "left_out": left_out}
    return Result(0, outputs=outputs)


def _is_left_out(change: dict[str, Any]) -> bool:
    """A file that only has another name or another mode has no changes to give."""
    only_moved = change["status"] in ("renamed", "changed") and not change.get("changes")
    return not change.get("patch") and not only_moved


def _patch(change: dict[str, Any]) -> str:
    """One file as `git diff` writes it. GitHub gives the changed lines without the names, and
    never the mode, so this writes the usual one."""
    before = change.get("previous_filename") or change["filename"]
    old, new = _name("a/", before), _name("b/", change["filename"])
    lines = [f"diff --git {old} {new}"]
    if change["status"] == "added":
        lines.append("new file mode 100644")
        old = "/dev/null"
    elif change["status"] == "removed":
        lines.append("deleted file mode 100644")
        new = "/dev/null"
    elif change["status"] == "renamed":
        lines += [f"rename from {_name('', before)}", f"rename to {_name('', change['filename'])}"]
    if patch := change.get("patch"):
        lines += [f"--- {old}", f"+++ {new}", patch.removesuffix("\n")]
    return "\n".join(lines) + "\n"


def _name(side: str, path: str) -> str:
    """In quotes when the name could end the line, so it cannot pretend to be another file."""
    name = side + path
    return name if name.isprintable() and '"' not in name else json.dumps(name, ensure_ascii=False)
