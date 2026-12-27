"""A scheduled flow reviews each merged merge request once (T11.11)."""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from skein import Skein
from skein.api import Run
from skein.sdk.driver import DriverError
from skein.testing import run_step
from skein_drivers_gitlab import ScriptedGitLab
from skein_drivers_model import Completion, Model

EXAMPLE = Path(__file__).parent.parent
SKEIN = str(Path(sys.executable).parent / "skein")
FLOW = "flows/review-merged.skein"


def merged(number: int, at: str = "") -> dict[str, Any]:
    """A merge request as GitLab lists it. Without a time it was merged after every run here."""
    return {
        "id": 100 + number,
        "iid": number,
        "title": f"Change {number}",
        "merged_at": at or f"2099-01-01T10:{number:02}:00Z",
    }


def change(text: str, **more: Any) -> dict[str, Any]:
    names = {"old_path": "app.py", "new_path": "app.py"}
    return {**names, "diff": f"@@ -1 +1 @@\n-old\n+{text}", **more}


class Reviewer(Model):
    """A model that keeps what it was shown. It fails for a change with the text `refused`: the
    service takes no such request. For `forbidden` the model itself does not answer."""

    def __init__(self) -> None:
        super().__init__()
        self.shown: list[str] = []

    def complete(
        self,
        prompt: str,
        system: str = "",
        history: Any = None,
        max_tokens: int = 0,
        temperature: float | None = None,
        images: Any = None,
        tools: Any = None,
    ) -> Completion:
        if "refused" in prompt:
            raise DriverError("the service refused the text", kind="invalid_request")
        if "forbidden" in prompt:
            raise DriverError("the model does not answer this", kind="refusal")
        self.shown.append(prompt)
        return Completion("Looks good.", None, "fake", 0, 0, "stop")


class Schedule:
    """The project in a folder of its own, with one run store for all its rounds."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.model = Reviewer()
        self.gitlab: Any = None
        self.rounds = 0

    def round(self, *found: dict[str, Any], changes: list[Any] | None = None, **more: Any) -> Run:
        """One round, in which GitLab lists these merge requests."""
        self.model = Reviewer()
        self.rounds += 1
        if changes is None:  # each its own, so no review comes from the result cache
            changes = [[change(f"round {self.rounds}, {place}")] for place in range(len(found))]
        self.gitlab = ScriptedGitLab(
            {
                "get_projects_merge_requests": list(found),
                "get_projects_merge_requests_diffs": {"$sequence": changes},
            }
        )
        return Skein(self.root).run(
            self.root / FLOW,
            executor="inline",
            driver_objects={"gitlab": self.gitlab, "model": self.model},
            **more,
        )

    def sent(self, capability: str) -> list[dict[str, Any]]:
        return [given for name, given in self.gitlab.calls if name == capability]

    def commented(self) -> list[int]:
        """The numbers of the merge requests that got a comment, in order."""
        calls = self.sent("post_projects_merge_requests_notes")
        return [int(given["noteable_id"]) for given in calls]


@pytest.fixture
def schedule(tmp_path: Path) -> Schedule:
    root = tmp_path / "review-merged"
    ignored = shutil.ignore_patterns("__pycache__", ".runs", "logs", "tests")
    shutil.copytree(EXAMPLE, root, ignore=ignored)
    return Schedule(root)


def test_two_rounds_that_overlap_review_each_merge_request_once(schedule: Schedule) -> None:
    run = schedule.round(merged(1), merged(2))
    assert run.status == "passed", run.explain()
    assert schedule.commented() == [1, 2] and len(schedule.model.shown) == 2
    run = schedule.round(merged(2), merged(3))
    assert run.status == "passed", run.explain()
    assert schedule.commented() == [3] and len(schedule.model.shown) == 1


def test_a_round_asks_for_what_was_merged_since_the_last_one_started(schedule: Schedule) -> None:
    since = []
    for _ in range(2):
        assert schedule.round().status == "passed"
        [asked] = schedule.sent("get_projects_merge_requests")
        since.append(datetime.fromisoformat(asked["merged_after"]))
    # The first round takes one interval before its own start, the second the start of the first.
    assert since[1] - since[0] == timedelta(minutes=5)


def test_a_round_without_a_new_merge_request_does_nothing(schedule: Schedule) -> None:
    run = schedule.round(merged(1, at="2020-01-01T10:00:00Z"))
    assert run.status == "passed", run.explain()
    assert schedule.commented() == [] and schedule.model.shown == []


def test_a_review_that_fails_comes_again_and_the_others_do_not(schedule: Schedule) -> None:
    found = (merged(1), merged(2), merged(3))
    run = schedule.round(*found, changes=[[change("a")], [change("refused")], [change("c")]])
    assert run.status == "failed"  # so {last.started} stays, and the next round looks again
    assert schedule.commented() == [1, 3]
    run = schedule.round(*found, changes=[[change("b")]])
    assert run.status == "passed", run.explain()
    assert schedule.commented() == [2]


def test_a_change_that_the_model_refuses_gets_a_comment_that_says_so(schedule: Schedule) -> None:
    found = (merged(1), merged(2))
    run = schedule.round(*found, changes=[[change("a")], [change("forbidden")]])
    assert run.status == "passed", run.explain()
    comments = {
        given["noteable_id"]: given["body"]["body"]
        for given in schedule.sent("post_projects_merge_requests_notes")
    }
    assert len(comments) == 2 and "Looks good." in comments[1]
    assert "refused" in comments[2] and "Looks good." not in comments[2]
    [settled] = run.settled
    assert (settled["reason"], settled["status"]) == ("refusal", "otherwise")
    run = schedule.round(*found)  # it is done: the next round does not ask or write again
    assert run.status == "passed" and schedule.commented() == [] and schedule.model.shown == []


@pytest.mark.parametrize("reason", ["unavailable", "auth", "invalid_request", "failed"])
def test_no_other_failure_ends_a_review(monkeypatch: pytest.MonkeyPatch, reason: str) -> None:
    path = EXAMPLE / "steps" / "not_reviewed.py"
    spec = importlib.util.spec_from_file_location("review_merged_not_reviewed", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    step = module.not_reviewed
    assert run_step(step, failure={"reason": "refusal"}).code == 0
    assert run_step(step, failure={"reason": reason}).code == 1


def test_the_comment_names_the_files_that_were_not_reviewed(schedule: Schedule) -> None:
    large = change("", old_path="data.json", new_path="data.json", too_large=True)
    schedule.round(merged(1), changes=[[change("a"), large]])
    [comment] = schedule.sent("post_projects_merge_requests_notes")
    assert "Looks good." in comment["body"]["body"] and "data.json" in comment["body"]["body"]


def test_a_change_that_is_too_long_is_not_shown_to_the_model(schedule: Schedule) -> None:
    run = schedule.round(merged(1), changes=[[change("x" * 300_000)]])
    assert run.status == "passed", run.explain()
    [comment] = schedule.sent("post_projects_merge_requests_notes")
    assert "too long" in comment["body"]["body"] and schedule.model.shown == []


def test_a_dry_run_writes_no_comment(schedule: Schedule) -> None:
    run = schedule.round(merged(1), dry_run=True)
    assert run.status == "passed", run.explain()
    assert schedule.commented() == [] and Skein(schedule.root).once_records() == []


def test_the_core_writes_a_crontab_line_for_the_flow(schedule: Schedule) -> None:
    files = Skein(schedule.root).triggers(["crontab"])
    assert not files.problems
    [text] = files.values()
    line = text.splitlines()[-1]
    assert line.startswith("*/5 * * * * ")
    assert str(schedule.root) in line and line.endswith(f"skein run {FLOW}")


def test_gitlab_ci_can_start_it_too(schedule: Schedule) -> None:
    files = Skein(schedule.root).triggers(["gitlab-ci"])
    assert not files.problems and FLOW in "".join(files.values())


def test_the_documented_command_twice(schedule: Schedule) -> None:
    def skein(*words: str) -> str:
        command = [SKEIN, *words]
        done = subprocess.run(
            command, cwd=schedule.root, capture_output=True, text=True, check=False
        )
        assert done.returncode == 0, done.stdout + done.stderr
        return done.stdout

    skein("run", FLOW)
    assert " once " not in skein("show", "last")
    skein("run", FLOW)
    assert " once " in skein("show", "last")
