"""A README begins with the logo, one sentence, the smallest flow that runs, and its output.
Each flow runs here, and prints what its page says."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from readme import absolute_path, logo, not_installed, read, run, same, up_of

ROOT = Path(__file__).resolve().parent.parent
# The README files that show what a package does. The one of a folder is an index and has no logo.
READMES = [
    ".",
    *(f"packages/{path.parent.name}" for path in sorted(ROOT.glob("packages/*/pyproject.toml"))),
    "templates/package",
]

HEADINGS = ["The files of this flow", "Install", "Settings", "The steps"]
# What only some packages have. It stands between the steps and the test.
MORE = re.compile(r"Start a flow from .+|Make it yours")
FENCED = re.compile(r"^```.*?^```$", re.S | re.M)
ROW = re.compile(r"^\| \[`(\w+)`\]\([^)]+\) \| (.+) \|$", re.M)


def headings(text: str) -> list[str]:
    return re.findall(r"^## (.+)$", FENCED.sub("", text), re.M)


@pytest.mark.parametrize("folder", READMES[1:])
def test_every_package_has_the_same_headings_in_the_same_order(folder: str) -> None:
    found = headings((ROOT / folder / "README.md").read_text(encoding="utf-8"))
    assert [name for name in found if not MORE.fullmatch(name)] == [
        *HEADINGS,
        "Limits",
        "Faults",
        "Test",
    ]
    assert found[: len(HEADINGS)] == HEADINGS and found[-1] == "Test"


@pytest.mark.parametrize("folder", READMES[1:])
def test_the_folders_of_every_package_have_the_same_headings(folder: str) -> None:
    [code] = (ROOT / folder / "src").glob("*/README.md")
    tests = ROOT / folder / "tests" / "README.md"
    assert headings(code.read_text(encoding="utf-8")) == [
        "Contents",
        "Dependencies",
        "Rules here",
        "Test",
    ]
    assert headings(tests.read_text(encoding="utf-8")) == ["Contents", "Rules here", "Test"]


@pytest.mark.parametrize("folder", READMES[1:-1])
def test_a_package_says_of_each_step_whether_it_is_safe_to_repeat(folder: str) -> None:
    text = (ROOT / folder / "README.md").read_text(encoding="utf-8")
    catalog = (ROOT / "STEPS.md").read_text(encoding="utf-8")
    safe = {
        part.partition("\n")[0]: "\n- Safe: yes" in part for part in catalog.split("\n### ")[1:]
    }
    rows = dict(ROW.findall(text.partition("\n## The steps\n")[2].partition("\n## ")[0]))
    assert rows
    if len({safe[name] for name in rows}) == 1:  # a column that says one word is a sentence
        word = "Every" if safe[next(iter(rows))] else "No"
        assert "\n| Step | Line |\n" in text
        assert f"\n{word} step here is safe to repeat" in text
    else:
        assert "\n| Step | Line | Safe to repeat |\n" in text
        told = {name: row.rpartition(" | ")[2] for name, row in rows.items()}
        assert told == {name: "yes" if safe[name] else "no" for name in rows}


@pytest.mark.parametrize("folder", READMES)
def test_the_readme_begins_with_a_flow_that_gives_this_output(folder: str) -> None:
    path = ROOT / folder / "README.md"
    readme = read(path.read_text(encoding="utf-8"), up_of(path, ROOT))
    output = run(readme, not_installed(path.parent))
    assert same(output, readme.output), output


GOOD = f"""{logo("")}
# hello

It says hello.

```skein
FLOW: Hello
```

```text
$ skein run flows/hello.skein
flows/hello.skein  1 scenario, 1 line

ok       line 3  say hello  Main                                  0.4 s
         took 0.4 s

passed   1 line in 0.5 s
         see it with: skein show 20261224-143336-d869
```

## The files of this flow

`skein.toml` names the steps:

```toml
[use]
```

## Install
"""


def test_the_parts_of_a_readme() -> None:
    readme = read(GOOD, "")
    assert readme.name == "hello"
    assert readme.files == {"flows/hello.skein": "FLOW: Hello\n", "skein.toml": "[use]\n"}
    assert same(readme.output, readme.output.replace("143336-d869", "150000-0a1b"))
    # How long a line and the run took is another number each time, and may be wider.
    assert same(readme.output, readme.output.replace("      0.4 s", "     12.0 s"))
    assert same(readme.output, readme.output.replace("in 0.5 s", "in 12.0 s"))
    # From 10 s on there is no decimal, and from a minute on there are minutes.
    assert same(readme.output, readme.output.replace("      0.4 s", "       13 s"))
    assert same(readme.output, readme.output.replace("in 0.5 s", "in 1 min 5 s"))
    # A time that a step says is part of its text.
    assert not same(readme.output, readme.output.replace("took 0.4 s", "took 0.5 s"))
    assert not same(readme.output, readme.output.replace("passed", "failed"))
    assert not same(readme.output, readme.output.replace("ok       line", "failed   line"))
    assert not same(readme.output, readme.output.replace(" in 0.5 s", ""))
    assert not same("returned value: in 0.4 s\n", "returned value: in 0.5 s\n")


@pytest.mark.parametrize(
    ("old", "new", "fault"),
    [
        ("<picture>", "# hello\n<picture>", "logo"),
        (logo(""), logo("../"), "logo"),
        ("It says hello.", "It says hello. It is small.", "one sentence"),
        ("It says hello.", "It says hello.\n\n## Install", "after the logo"),
        ("```text", "Its output:\n\n```text", "after the logo"),
        ("```text\n$ skein", "```text\nskein", "after the logo"),
        ("flows/hello.skein", "hello", "does not name the flow"),
        ("`skein.toml` names the steps:\n\n", "", "no line with its path"),
    ],
)
def test_a_readme_out_of_order_is_refused(old: str, new: str, fault: str) -> None:
    with pytest.raises(ValueError, match=fault):
        read(GOOD.replace(old, new, 1), "")


@pytest.mark.parametrize(
    ("shown", "refused"),
    [
        ("         /home/ada/project/\n         data/help/a.md\n", True),
        ("         saved /private/var/folders/z4/T/tmp1/a.md\n", True),
        ("folder: /tmp/hello/.runs\n", True),
        ("         data/help/a.md and ../tmp/a.md\n", False),
        ("         https://example.com/home/a\n", False),
    ],
)
def test_an_output_with_an_absolute_path_is_refused(shown: str, refused: bool) -> None:
    assert bool(absolute_path(shown)) is refused
