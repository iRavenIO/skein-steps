"""The support desk answers each ticket once, by email or with an issue (T11.10)."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from skein import Skein
from skein.api import Run
from skein.sdk.driver import DriverError
from skein_drivers_email import Email
from skein_drivers_gitlab import ScriptedGitLab
from skein_drivers_slack import ScriptedSlack

EXAMPLE = Path(__file__).parent.parent
SKEIN = str(Path(sys.executable).parent / "skein")
FLOW = "flows/answer-tickets.skein"
TICKETS = "data/tickets.csv"
UNCLEAR, REFUND = "5", "6"  # the label is not clear; the answer promises what no page says
ANSWERED = {"1", "2", "3", "4", "7", "8", "9", "10"}


class Mailbox(Email):
    """A mail server that keeps what it got. It fails for the addresses in `lost`."""

    def __init__(self, lost: tuple[str, ...] = ()) -> None:
        super().__init__()
        self.lost = lost
        self.sent: list[dict[str, str]] = []

    def send(
        self,
        to: Any,
        subject: str,
        body: str,
        cc: Any = None,
        bcc: Any = None,
        html: str | None = None,
        attachments: list[str] | None = None,
        reply_to: str | None = None,
    ) -> dict[str, str]:
        if to in self.lost:
            raise DriverError("the connection broke", kind="timeout")
        self.sent.append({"to": to, "subject": subject, "body": body})
        return {"id": f"<{to}>"}


class BrokenSlack(ScriptedSlack):
    """A Slack that takes no message, for the reason `kind`."""

    def __init__(self, kind: str) -> None:
        super().__init__()
        self.kind = kind

    def chat_post_message(self, *args: Any, **more: Any) -> Any:
        raise DriverError("Slack is not there", kind=self.kind)


class Desk:
    """The project in a folder of its own, with one run store for all its runs."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.mail = Mailbox()
        self.gitlab: Any = ScriptedGitLab()
        self.slack: Any = ScriptedSlack()

    def run(self, tickets: str = TICKETS, **options: Any) -> Run:
        """One run, with drivers that have seen nothing yet."""
        self.mail = Mailbox(options.pop("lost", ()))
        self.gitlab, self.slack = ScriptedGitLab(), options.pop("slack", None) or ScriptedSlack()
        drivers = {"email": self.mail, "gitlab": self.gitlab, "slack": self.slack}
        return Skein(self.root).run(
            self.root / FLOW,
            {"tickets": tickets},
            executor="inline",
            driver_objects=drivers,
            **options,
        )

    def only(self, *numbers: str) -> str:
        """A file with these tickets of the example."""
        first, *lines = (self.root / TICKETS).read_text(encoding="utf-8").splitlines()
        kept = [line for line in lines if line.split(",")[0] in numbers]
        (self.root / "data" / "some.csv").write_text("\n".join([first, *kept]) + "\n")
        return "data/some.csv"

    def mailed(self) -> set[str]:
        """The numbers of the tickets that got a mail: customer-3@example.com is ticket 3."""
        return {mail["to"].partition("@")[0].rpartition("-")[2] for mail in self.mail.sent}

    def issues(self) -> dict[str, str]:
        """Title and description of each issue that was opened."""
        bodies = [sent["body"] for _, sent in self.gitlab.calls]
        return {body["title"]: body["description"] for body in bodies}

    def posts(self) -> list[tuple[str, str]]:
        return [(sent["channel"], sent["text"]) for _, sent in self.slack.calls]


@pytest.fixture
def desk(tmp_path: Path) -> Iterator[Desk]:
    root = tmp_path / "support-desk"
    ignored = shutil.ignore_patterns("__pycache__", ".runs", "logs", "tests")
    shutil.copytree(EXAMPLE, root, ignore=ignored)
    sys.path.insert(0, str(root))
    yield Desk(root)
    sys.path.remove(str(root))


def test_each_ticket_gets_a_mail_or_an_issue(desk: Desk) -> None:
    run = desk.run()
    assert run.status == "passed", run.explain()
    assert run.exit_status == 0 and run.dir is not None
    assert desk.mailed() == ANSWERED and len(desk.mail.sent) == len(ANSWERED)
    [paid] = [mail for mail in desk.mail.sent if mail["to"] == "customer-3@example.com"]
    assert paid["subject"] == "Re: Paid twice" and "within 14 days" in paid["body"]
    path = run.dir / run.outputs("rows")["file"]["$file"]
    results = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert len(results) == 10 and "<customer-3@example.com>" in results
    [(channel, text)] = desk.posts()
    assert channel == "C0SUPPORT"
    assert text == "10 tickets: 8 answered by email, 2 with a person, 0 failed."


def test_an_unclear_ticket_and_a_rejected_answer_go_to_a_person(desk: Desk) -> None:
    run = desk.run(desk.only("1", UNCLEAR, REFUND))
    assert run.status == "passed", run.explain()
    assert desk.issues() == {
        "Help": "the label was not clear",
        "Money back": "the answer was not in the help pages",
    }
    assert desk.mailed() == {"1"}


def test_a_ticket_that_was_mailed_before_is_not_mailed_again(desk: Desk) -> None:
    desk.run(desk.only("1", "2"))
    assert desk.mailed() == {"1", "2"}
    run = desk.run(desk.only("1", "2", "3"))
    assert run.status == "passed", run.explain()
    assert desk.mailed() == {"3"}
    assert desk.posts()[0][1].startswith("3 tickets: 3 answered")


def test_a_second_run_of_the_same_tickets_sends_nothing_to_a_customer(desk: Desk) -> None:
    first = desk.run()
    run = desk.run()
    assert run.status == "passed", run.explain()
    assert desk.mail.sent == [] and desk.gitlab.calls == []
    assert run.outputs("triage")["results"] == first.outputs("triage")["results"]
    assert len(desk.posts()) == 1  # the summary belongs to the run, not to a ticket


def test_a_dry_run_sends_nothing(desk: Desk) -> None:
    run = desk.run(dry_run=True)
    assert run.status == "passed", run.explain()
    assert desk.mail.sent == [] and desk.gitlab.calls == [] and desk.slack.calls == []
    assert Skein(desk.root).once_records() == []
    desk.run()
    assert desk.mailed() == ANSWERED  # the dry run left no mark


def test_a_lost_answer_is_one_failed_pass_and_is_not_sent_again(desk: Desk) -> None:
    run = desk.run(lost=("customer-3@example.com",))
    assert run.status == "passed" and run.exit_status == 5, run.explain()
    assert desk.posts()[0][1].endswith("1 failed.")
    run = desk.run()  # the server is well again, but nobody knows whether the mail went out
    assert run.exit_status == 5 and desk.mail.sent == []
    engine = Skein(desk.root)
    [record] = [r for r in engine.once_records() if r["state"] == "started"]
    engine.forget_once(record["hash"])
    run = desk.run()
    assert run.exit_status == 0 and desk.mailed() == {"3"}


@pytest.mark.parametrize("kind", ["auth", "timeout"])  # not sent; nobody knows whether it was
def test_a_summary_that_cannot_be_posted_does_not_fail_the_run(desk: Desk, kind: str) -> None:
    run = desk.run(desk.only("1", UNCLEAR), slack=BrokenSlack(kind))
    assert run.status == "passed" and run.exit_status == 0, run.explain()
    assert desk.mailed() == {"1"} and len(desk.issues()) == 1
    assert run.dir is not None and run.outputs("rows")["file"]
    [settled] = run.settled
    assert settled["status"] == "skipped"
    run = desk.run(desk.only("1", UNCLEAR))  # the next run posts its own summary
    assert run.settled == [] and len(desk.posts()) == 1
    assert desk.mail.sent == [] and desk.gitlab.calls == []


def test_a_run_that_fails_is_reported(desk: Desk) -> None:
    lost = tuple(f"customer-{number}@example.com" for number in ANSWERED)
    run = desk.run(lost=lost)
    assert run.status == "failed"
    [(channel, text)] = desk.posts()
    assert channel == "C0ALERTS" and text == f"The run {run.id} failed."


def test_the_documented_command_and_where_its_lines_run(desk: Desk) -> None:
    def skein(command: str) -> subprocess.CompletedProcess[str]:
        words = [SKEIN, command, FLOW, "--input", f"tickets={TICKETS}"]
        return subprocess.run(words, cwd=desk.root, capture_output=True, text=True, check=False)

    planned = skein("plan").stdout
    assert "| answer | apart | container" in planned and "| kind | here | - |" in planned
    done = skein("run")
    assert done.returncode == 0, done.stdout + done.stderr
