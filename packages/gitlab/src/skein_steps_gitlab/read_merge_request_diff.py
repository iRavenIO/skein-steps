"""`GIVEN the diff of the merge request {id} of {project}`: read what it changes."""

from __future__ import annotations

import json
from typing import Any

from skein import File, Result, given

from skein_steps_gitlab.values import NUMBER, NUMBER_RULE, PROJECT


@given(
    "the diff of the merge request {id} of {project}",
    params={"id": NUMBER, "project": PROJECT},
    examples=["GIVEN the diff of the merge request 12 of my-group/my-project"],
    drivers={"gitlab": ["get_projects_merge_requests_diffs"]},
    rules={"id": NUMBER_RULE, "project": "required"},
    outputs={"file": File, "count": int, "left_out": list[str]},
)
def read_merge_request_diff(ctx: Any, id: int, project: str) -> Result:
    """Read the changes of a merge request of GitLab, as a file in the form of `git diff`.
    `left_out` names the files whose changes GitLab does not give, because they are too large."""
    changes = ctx.drivers.gitlab.get_projects_merge_requests_diffs(project, id)
    target = ctx.workdir / "merge_request.diff"
    with target.open("wb") as file:
        for change in changes:
            file.write(_patch(change).encode("utf-8", "backslashreplace"))
    left_out = [c["new_path"] for c in changes if c.get("too_large") or c.get("collapsed")]
    outputs = {"file": File(target), "count": len(changes), "left_out": left_out}
    return Result(0, outputs=outputs)


def _patch(change: dict[str, Any]) -> str:
    """One file as `git diff` writes it. GitLab gives the changed lines without the names."""
    old, new = _name("a/", change["old_path"]), _name("b/", change["new_path"])
    lines = [f"diff --git {old} {new}"]
    if change.get("new_file"):
        lines.append(f"new file mode {change['b_mode']}")
        old = "/dev/null"
    elif change.get("deleted_file"):
        lines.append(f"deleted file mode {change['a_mode']}")
        new = "/dev/null"
    elif change.get("renamed_file"):
        lines += [f"rename from {_name('', change['old_path'])}"]
        lines += [f"rename to {_name('', change['new_path'])}"]
    if diff := change.get("diff"):
        lines += [f"--- {old}", f"+++ {new}", diff.removesuffix("\n")]
    return "\n".join(lines) + "\n"


def _name(side: str, path: str) -> str:
    """In quotes when the name could end the line, so it cannot pretend to be another file."""
    name = side + path
    return name if name.isprintable() and '"' not in name else json.dumps(name, ensure_ascii=False)
