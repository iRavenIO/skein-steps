"""Tests of `read_pull_request_diff`."""

from __future__ import annotations

from typing import Any

LINE = "  GIVEN the diff of the pull request 1 of octo/hello\n    AS [diff]\n"


def change(name: str, status: str, patch: str | None = None, **more: Any) -> dict[str, Any]:
    changes = 1 if patch else 0
    found = {"filename": name, "status": status, "changes": changes, **more}
    return {**found, "patch": patch} if patch else found


def test_read_pull_request_diff(project: Any) -> None:
    github = project.github()
    run = project.run(LINE, github)
    assert run.status == "passed", run.explain()
    [(name, asked)] = github.calls
    assert name == "pulls_list_files" and asked["pull_number"] == 1
    assert project.text(run, "diff") == (
        "diff --git a/file1.txt b/file1.txt\n--- a/file1.txt\n+++ b/file1.txt\n"
        "@@ -1,2 +1,2 @@\n Hello\n-World\n+world\n"
    )
    found = run.outputs("diff")
    assert found["count"] == 1 and found["left_out"] == []
    assert found["file"]["$file"].endswith("/pull_request.diff")


def test_read_pull_request_diff_with_every_kind_of_change(project: Any) -> None:
    changes = [
        change("new.txt", "added", "@@ -0,0 +1 @@\n+a"),
        change("old.txt", "removed", "@@ -1 +0,0 @@\n-a"),
        change("b.txt", "renamed", previous_filename="a.txt"),
        change("big.sql", "modified", changes=90000),
        change("logo.png", "added"),
        change("x\ndiff --git a/y b/y", "modified", "@@ -1 +1 @@\n-a\n+b"),
    ]
    run = project.run(LINE, project.github(pulls_list_files=changes))
    assert run.status == "passed", run.explain()
    assert project.text(run, "diff") == (
        "diff --git a/new.txt b/new.txt\nnew file mode 100644\n"
        "--- /dev/null\n+++ b/new.txt\n@@ -0,0 +1 @@\n+a\n"
        "diff --git a/old.txt b/old.txt\ndeleted file mode 100644\n"
        "--- a/old.txt\n+++ /dev/null\n@@ -1 +0,0 @@\n-a\n"
        "diff --git a/a.txt b/b.txt\nrename from a.txt\nrename to b.txt\n"
        "diff --git a/big.sql b/big.sql\n"
        "diff --git a/logo.png b/logo.png\nnew file mode 100644\n"
        # The name of a file cannot pretend to be another file.
        'diff --git "a/x\\ndiff --git a/y b/y" "b/x\\ndiff --git a/y b/y"\n'
        '--- "a/x\\ndiff --git a/y b/y"\n+++ "b/x\\ndiff --git a/y b/y"\n@@ -1 +1 @@\n-a\n+b\n'
    )
    assert run.outputs("diff")["count"] == 6
    assert run.outputs("diff")["left_out"] == ["big.sql", "logo.png"]


def test_a_diff_with_more_files_than_github_gives_fails(project: Any) -> None:
    """GitHub stops at 3000 files and does not say so."""
    changes = [change(f"{n}.txt", "added") for n in range(3000)]
    run = project.run(LINE, project.github(pulls_list_files=changes))
    assert run.status == "failed" and "3000" in run.explain()
