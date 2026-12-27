"""A project that uses the packages of several services with the same sentence: the line says which
one it means."""

from __future__ import annotations

from pathlib import Path

import pytest
from skein import Skein

SERVICES = {"jira": "ScriptedJira", "gitlab": "ScriptedGitLab", "github": "ScriptedGitHub"}
# What the fake of each service gives for a new issue.
OPENED = {
    "jira": {"key": "EX-3", "id": "10004"},
    "gitlab": {
        "id": 76,
        "iid": 6,
        "url": "https://gitlab.example.com/my-group/my-project/-/issues/6",
    },
    "github": {
        "id": 1,
        "number": 1347,
        "url": "https://github.com/octocat/Hello-World/issues/1347",
    },
}
ISSUE = "  THEN the issue Printer broken is opened in my-group/support\n    AS [found]\n"


def project(root: Path, *order: str) -> Skein:
    named = ", ".join(f'"skein-steps-{name}"' for name in order)
    toml = f'[skein]\nflows = "flows/"\n\n[use]\nsteps = [{named}]\n'
    for name in order:
        toml += f'\n[drivers.{name}]\nuse = "skein_drivers_{name}:{SERVICES[name]}"\n'
    (root / "flows").mkdir()
    (root / "skein.toml").write_text(toml)
    return Skein(root)


def flow(root: Path, body: str) -> Path:
    path = root / "flows" / "test.skein"
    path.write_text("FLOW: Test\n\n" + body)
    return path


@pytest.mark.parametrize("order", [tuple(SERVICES), tuple(reversed(SERVICES))])
@pytest.mark.parametrize("service", list(SERVICES))
def test_with_takes_the_step_of_its_service(
    tmp_path: Path, order: tuple[str, ...], service: str
) -> None:
    skein = project(tmp_path, *order)
    run = skein.run(flow(tmp_path, ISSUE + f"    WITH [{service}]\n"), executor="inline")
    assert run.status == "passed", run.explain()
    assert run.outputs("found") == OPENED[service]


def test_without_with_the_line_is_a_problem(tmp_path: Path) -> None:
    skein = project(tmp_path, *SERVICES)
    [problem] = skein.check(flow(tmp_path, ISSUE))
    assert problem.code == "P052"
    assert all(f"skein-steps-{name}" in problem.message for name in SERVICES)
    assert problem.hint is not None and "WITH" in problem.hint


# The sentences that only GitLab and GitHub share.
@pytest.mark.parametrize(
    "line",
    [
        "  GIVEN the file README.md of my-group/support at main\n    AS [found]\n",
        "  GIVEN the issues of my-group/support matching printer\n    AS [found]\n",
    ],
)
def test_a_line_that_reads_says_it_too(tmp_path: Path, line: str) -> None:
    skein = project(tmp_path, *SERVICES)
    assert [problem.code for problem in skein.check(flow(tmp_path, line))] == ["P052"]
    for service in ("gitlab", "github"):
        run = skein.run(flow(tmp_path, line + f"    WITH [{service}]\n"), executor="inline")
        assert run.status == "passed", run.explain()
        assert run.outputs("found")["file"]
