"""Tests of `read_merge_request_diff`."""

from __future__ import annotations

from typing import Any

DIFF = "  GIVEN the diff of the merge request 1 of my-group/my-project\n    AS [diff]\n"


def change(old: str, new: str, diff: str, **flags: bool) -> dict[str, Any]:
    return {"old_path": old, "new_path": new, "a_mode": "100644", "b_mode": "100644",
            "diff": diff, **flags}  # fmt: skip


def test_read_merge_request_diff(project: Any) -> None:
    gitlab = project.gitlab()
    run = project.run(DIFF, gitlab)
    assert run.status == "passed", run.explain()
    [(name, asked)] = gitlab.calls
    assert name == "get_projects_merge_requests_diffs" and asked["merge_request_iid"] == 1
    assert project.text(run, "diff") == (
        "diff --git a/README b/README\n--- a/README\n+++ b/README\n@@ -1 +1 @@\n-Title\n+README\n"
    )
    found = run.outputs("diff")
    assert found["count"] == 1 and found["left_out"] == []
    assert found["file"]["$file"].endswith("/merge_request.diff")


def test_read_merge_request_diff_with_every_kind_of_change(project: Any) -> None:
    changes = [
        change("new.txt", "new.txt", "@@ -0,0 +1 @@\n+a\n", new_file=True),
        change("old.txt", "old.txt", "@@ -1 +0,0 @@\n-a\n", deleted_file=True),
        change("a.txt", "b.txt", "", renamed_file=True),
        change("big.sql", "big.sql", "", too_large=True),
        change("lock.json", "lock.json", "", collapsed=True),
        change("x\ndiff --git a/y b/y", "x\ndiff --git a/y b/y", "@@ -1 +1 @@\n-a\n+b\n"),
    ]
    run = project.run(DIFF, project.gitlab(get_projects_merge_requests_diffs=changes))
    assert run.status == "passed", run.explain()
    assert project.text(run, "diff") == (
        "diff --git a/new.txt b/new.txt\nnew file mode 100644\n"
        "--- /dev/null\n+++ b/new.txt\n@@ -0,0 +1 @@\n+a\n"
        "diff --git a/old.txt b/old.txt\ndeleted file mode 100644\n"
        "--- a/old.txt\n+++ /dev/null\n@@ -1 +0,0 @@\n-a\n"
        "diff --git a/a.txt b/b.txt\nrename from a.txt\nrename to b.txt\n"
        "diff --git a/big.sql b/big.sql\n"
        "diff --git a/lock.json b/lock.json\n"
        # The name of a file cannot pretend to be another file.
        'diff --git "a/x\\ndiff --git a/y b/y" "b/x\\ndiff --git a/y b/y"\n'
        '--- "a/x\\ndiff --git a/y b/y"\n+++ "b/x\\ndiff --git a/y b/y"\n@@ -1 +1 @@\n-a\n+b\n'
    )
    assert run.outputs("diff")["count"] == 6
    assert run.outputs("diff")["left_out"] == ["big.sql", "lock.json"]
