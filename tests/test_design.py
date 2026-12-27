"""The logo files are those of the design, and no page or file brings a look of its own.

What a repository may hold is in docs/design-use.md of the workspace: no colour, no picture but
the logo, no font, and diagrams in Mermaid with the class lines below. How an output looks in a
terminal is the work of `skein.look` in the core."""

from __future__ import annotations

import hashlib
import re
import subprocess
from pathlib import Path

import pytest
from readme import logo

ROOT = Path(__file__).resolve().parent.parent
LOGO = ROOT / "docs" / "logo"
# There when the workspace is beside us.
DESIGN = ROOT.parent / "design" / "iraven" / "logo"
USE = ROOT.parent / "docs" / "design-use.md"
SHA256 = {
    "skein-ink.svg": "6302ff295dc537a161a6198c22f0027fcbbaf45666ce5cbd3a788e5410e3f644",
    "skein-white.svg": "9738800e6fee06120d1aadff1bdc89f7635964e6c5f6879139b79d5260f8e41e",
}

PICTURES = {".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".pdf"}
FONTS = {".woff", ".woff2", ".ttf", ".otf", ".eot"}
# `#` with fewer than six digits and no letter is the number of an issue, not a colour.
HEX = r"(?<![\w/&.)-])#(?:[0-9A-Fa-f]{8}|[0-9A-Fa-f]{6}|(?=[0-9]*[A-Fa-f])[0-9A-Fa-f]{3,4})\b"
COLOUR = re.compile(rf"{HEX}|\b(?:rgb|hsl)a?\(\s*\d")
IMAGE = re.compile(r"!\[[^\]]*\][(\[]|<img\b|<svg\b|<picture\b", re.I)
DIAGRAM = re.compile(r"^ *```mermaid\n(.*?)^ *```", re.S | re.M)
LOOK = re.compile(r"%%\{|(?:classDef|style|linkStyle)\b")
# The only lines that may hold a colour, each as a whole.
CLASSES = """\
classDef main fill:#FF8A5C,stroke:#C4481A,color:#0C2029,stroke-width:2px
classDef part stroke:#137D75,stroke-width:2px""".splitlines()
# What only `skein.look` does: write an escape code, and ask whether there is a terminal.
TERMINAL = re.compile(r"\\(?:x1b|033|u001b|N\{ESCAPE\})|\x1b|\bchr\((?:27|0x1b)\)|\bisatty\b", re.I)


def files() -> list[Path]:
    """The files git knows or would add, but not the task files, which are history."""
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split("\0")
    paths = [ROOT / name for name in listed if name and not name.startswith("tasks/")]
    return [path for path in paths if path.is_file()]


def diagram_faults(diagram: str) -> list[str]:
    """What a Mermaid diagram says about its look beyond the class lines."""
    lines = [line.strip() for line in diagram.splitlines()]
    rest = [line for line in lines if line not in CLASSES]
    faults = [line for line in rest if LOOK.match(line) or COLOUR.search(line)]
    used = re.findall(r":::(\w+)", diagram)
    for line in rest:
        if found := re.match(r"class\s+(\S+)\s+(\w+)", line):
            used += [found[2]] * len(found[1].split(","))
    defined = {line.split()[1] for line in lines if line in CLASSES}
    faults += [f"no class line for {name}" for name in sorted({*used} - defined)]
    if used.count("main") > 1:
        faults.append("more than one main")
    return faults


def page_faults(text: str, up: str = "") -> list[str]:
    """What a page may not hold: a picture but the logo, a colour, a look of a diagram."""
    faults = [fault for found in DIAGRAM.findall(text) for fault in diagram_faults(found)]
    rest = DIAGRAM.sub("", text).removeprefix(logo(up))
    return faults + [
        line for line in rest.splitlines() if IMAGE.search(line) or COLOUR.search(line)
    ]


@pytest.mark.parametrize("name", SHA256)
def test_a_logo_file_is_the_one_of_the_design(name: str) -> None:
    ours = (LOGO / name).read_bytes()
    assert hashlib.sha256(ours).hexdigest() == SHA256[name]
    if DESIGN.is_dir():
        assert ours == (DESIGN / name).read_bytes()


@pytest.mark.skipif(not USE.is_file(), reason="the workspace is not beside this repository")
def test_the_class_lines_are_those_of_the_design() -> None:
    assert re.findall(r"^classDef .*$", USE.read_text(encoding="utf-8"), re.M) == CLASSES


def test_the_folder_holds_nothing_else() -> None:
    assert {path.name for path in LOGO.iterdir()} == {*SHA256, "README.md"}


def test_there_is_no_other_picture_and_no_font() -> None:
    found = [
        path.relative_to(ROOT)
        for path in files()
        if path.suffix.lower() in PICTURES | FONTS and path.parent != LOGO
    ]
    # A picture that a test gives to a step is data, not a view.
    assert [path for path in found if "tests" not in path.parts] == []


def test_no_file_holds_a_colour_and_no_page_another_picture() -> None:
    faults: dict[str, list[str]] = {}
    for path in files():
        data = path.read_bytes()
        if path == Path(__file__).resolve() or path.parent == LOGO or b"\0" in data:
            continue
        text = data.decode("utf-8", errors="replace")
        if path.suffix == ".md":
            found = page_faults(text, "../" * (len(path.relative_to(ROOT).parts) - 1))
        else:
            found = [line for line in text.splitlines() if COLOUR.search(line)]
        if found:
            faults[str(path.relative_to(ROOT))] = found
    assert faults == {}


def test_no_code_writes_an_escape_code_or_asks_for_a_terminal() -> None:
    faults = {
        str(path.relative_to(ROOT)): found
        for path in files()
        if path.suffix == ".py" and path != Path(__file__).resolve()
        if (found := TERMINAL.findall(path.read_text(encoding="utf-8")))
    }
    assert faults == {}


@pytest.mark.parametrize(
    "code",
    [
        r'print("\x1b[31mfailed")',
        r'print("\033[1mhello")',
        'print("\x1b[2K")',
        "print(chr(27))",
        "sys.stdout.isatty()",
    ],
)
def test_the_check_sees_an_escape_code(code: str) -> None:
    assert TERMINAL.search(code)


GOOD = "\n".join(["flowchart LR", "  a[Step]:::main --> b[Driver]", "  class b part", *CLASSES])


@pytest.mark.parametrize(
    ("text", "faults"),
    [
        (logo("") + "\n# Skein\n", 0),
        (logo("../../"), 2),  # the paths of another folder
        ("\n" + logo(""), 2),  # not at the top
        ("[![build](https://example.com/badge.svg)](https://example.com)", 1),
        ("![a flow](flow.png)", 1),
        ('<img src="flow.png">', 1),
        ("The accent is #FF8A5C.", 1),
        ("`#fa0` and `rgb(1, 2, 3)`", 1),
        ("See #123 and [how](docs/steps.md#add).", 0),
        (f"```mermaid\n{GOOD}\n```\n", 0),
        (f"```mermaid\n%%{{init: {{'theme': 'dark'}}}}%%\n{GOOD}\n```\n", 1),
        (f"```mermaid\n{GOOD}\nstyle b fill:#fff\n```\n", 1),
        (f"```mermaid\n{GOOD}\nclassDef other stroke:red\n```\n", 1),
        (f"```mermaid\n{GOOD}\nc:::other\n```\n", 1),
        (f"```mermaid\n{GOOD}\nc:::main\n```\n", 1),
        (f"```mermaid\n{GOOD}\nclassDef tools stroke:#137D75,stroke-width:2px\n```\n", 1),
        ("```mermaid\nflowchart LR\n  a:::part\n```\n", 1),
    ],
)
def test_the_check_sees_a_fault(text: str, faults: int) -> None:
    assert len(page_faults(text)) == faults
