"""Create a step package or a step from templates/package.

    uv run python scripts/new.py package <package>        # a package with one step
    uv run python scripts/new.py step <package> <step>    # a step module and its test

Names are lower case (letters, digits, underscores). A new step is registered in the
package's `skein.steps` entry points. Then edit the pattern, fields and body, and run
`make check`.
"""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "package"
NAME = re.compile(r"[a-z][a-z0-9_]*")


def new_package(name: str) -> int:
    target = ROOT / "packages" / name
    if target.exists():
        print(f"{target} exists already", file=sys.stderr)
        return 1
    shutil.copytree(TEMPLATE, target, ignore=shutil.ignore_patterns("__pycache__"))
    replacements = [
        ("Example steps: the template for new step packages.", f"The {name} steps."),
        (
            "The template for a new step package. Copy it with `scripts/new.py package <name>`; "
            "do not install it.",
            f"The {name} steps for Skein. Describe what they are for here.",
        ),
        ("skein_steps_example", f"skein_steps_{name}"),
        ("skein-steps-example", f"skein-steps-{name.replace('_', '-')}"),
        # the template's step is named after the package, so two packages never both have `echo`
        (f"skein_steps_{name}.echo", f"skein_steps_{name}.{name}_echo"),
        ('echo = "', f'{name}_echo = "'),
        ("step-echo", f"step-{name}_echo"),
        ('"echo {text}"', f'"{name} echo {{text}}"'),
        ("THEN echo hello", f"THEN {name} echo hello"),
        ("def echo(", f"def {name}_echo("),
        ('"echo.py"', f'"{name}_echo.py"'),
        ('outputs("echo")', f'outputs("{name}_echo")'),
        ("def test_echo_gives", f"def test_{name}_echo_gives"),
    ]
    for path in sorted(target.rglob("*")):
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            for old, new in replacements:
                text = text.replace(old, new)
            path.write_text(text, encoding="utf-8")
    (target / "src" / "skein_steps_example").rename(target / "src" / f"skein_steps_{name}")
    source = target / "src" / f"skein_steps_{name}"
    (source / "echo.py").rename(source / f"{name}_echo.py")
    (target / "tests" / "test_echo.py").rename(target / "tests" / f"test_{name}_echo.py")
    print(f"created {target.relative_to(ROOT)} with the step {name}_echo; next: CONTRIBUTING.md")
    return 0


def new_step(package: str, step: str) -> int:
    folder = ROOT / "packages" / package
    module_dir = folder / "src" / f"skein_steps_{package}"
    if not module_dir.is_dir():
        print(
            f"no package {package}: create it first with `new.py package {package}`",
            file=sys.stderr,
        )
        return 1
    module = module_dir / f"{step}.py"
    test = folder / "tests" / f"test_{step}.py"
    if module.exists() or test.exists():
        print(f"{module} or {test} exists already", file=sys.stderr)
        return 1
    source = (TEMPLATE / "src" / "skein_steps_example" / "echo.py").read_text(encoding="utf-8")
    module.write_text(
        source.replace('"echo {text}"', f'"{step.replace("_", " ")} {{text}}"')
        .replace("def echo(", f"def {step}(")
        .replace('"echo"', f'"{step}"')
        .replace("THEN echo", f"THEN {step.replace('_', ' ')}"),
        encoding="utf-8",
    )
    test_source = (TEMPLATE / "tests" / "test_echo.py").read_text(encoding="utf-8")
    test.write_text(
        test_source.replace("skein_steps_example", f"skein_steps_{package}")
        .replace('"echo.py"', f'"{step}.py"')
        .replace("THEN echo", f"THEN {step.replace('_', ' ')}")
        .replace('outputs("echo")', f'outputs("{step}")')
        .replace("def test_echo_gives", f"def test_{step}_gives")
        .replace("FEATURE: Echo", f"FEATURE: {step}"),
        encoding="utf-8",
    )
    pyproject = folder / "pyproject.toml"
    text = pyproject.read_text(encoding="utf-8")
    group = '[project.entry-points."skein.steps"]\n'
    if group not in text:
        print(f"{pyproject} has no {group.strip()} table", file=sys.stderr)
        return 1
    entry = f'{step} = "skein_steps_{package}.{step}"\n'
    pyproject.write_text(text.replace(group, group + entry, 1), encoding="utf-8")
    print(f"created {module.relative_to(ROOT)} and {test.relative_to(ROOT)}; registered it")
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    if len(args) == 2 and args[0] == "package" and NAME.fullmatch(args[1]):
        return new_package(args[1])
    if len(args) == 3 and args[0] == "step" and all(NAME.fullmatch(a) for a in args[1:]):
        return new_step(args[1], args[2])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
