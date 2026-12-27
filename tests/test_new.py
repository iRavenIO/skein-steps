"""`scripts/new.py package` and `step` make code that lints and passes its own tests."""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

import readme
import yaml

ROOT = Path(__file__).resolve().parent.parent


def run(*command: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=False)


def layout(tmp_path: Path) -> Path:
    repository = tmp_path / "Steps"
    for name in ("scripts", "templates"):
        shutil.copytree(
            ROOT / name, repository / name, ignore=shutil.ignore_patterns("__pycache__")
        )
    (repository / "packages").mkdir()
    return repository


def test_a_new_package_and_a_new_step_lint_and_pass_their_tests(tmp_path: Path) -> None:
    repository = layout(tmp_path)
    made = run(sys.executable, "scripts/new.py", "package", "demo", cwd=repository)
    assert made.returncode == 0, made.stderr
    more = run(sys.executable, "scripts/new.py", "step", "demo", "sum_up", cwd=repository)
    assert more.returncode == 0, more.stderr
    package = repository / "packages" / "demo"
    source = package / "src" / "skein_steps_demo"
    assert (source / "demo_echo.py").is_file() and (source / "sum_up.py").is_file()
    assert (package / "tests" / "test_sum_up.py").is_file()
    entry_points = (package / "pyproject.toml").read_text()
    assert 'demo_echo = "skein_steps_demo.demo_echo"' in entry_points
    assert 'sum_up = "skein_steps_demo.sum_up"' in entry_points
    skein = Path(sys.executable).parent / "skein"
    linted = run(str(skein), "lint", str(package), cwd=repository)
    assert linted.returncode == 0, linted.stdout + linted.stderr
    tested = run(
        sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--rootdir", str(package),
        "-o", f"pythonpath={source.parent}", "-o", "addopts=--import-mode=importlib",
        str(package / "tests"), cwd=package,
    )  # fmt: skip
    assert tested.returncode == 0, tested.stdout + tested.stderr


def test_the_readme_of_a_new_package_begins_with_a_flow_that_runs(tmp_path: Path) -> None:
    repository = layout(tmp_path)
    made = run(sys.executable, "scripts/new.py", "package", "demo", cwd=repository)
    assert made.returncode == 0, made.stderr
    package = repository / "packages" / "demo"
    text = (package / "README.md").read_text(encoding="utf-8")
    page = readme.read(text, readme.RAW)
    assert page.name == "skein-steps-demo"
    assert "template" not in text
    page_url = "https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-demo_echo.md"
    assert f"[`demo_echo`]({page_url}) | `THEN demo echo {{text}}`" in text
    assert "uv add skein-steps-demo " in text
    assert "uv run pytest packages/demo -q\nuv run skein lint packages/demo\n" in text
    for page_of_a_folder in (
        package / "src/skein_steps_demo/README.md",
        package / "tests/README.md",
    ):
        text = page_of_a_folder.read_text(encoding="utf-8")
        assert "template" not in text and "example" not in text
        for link in re.findall(r"\]\(([^)#]+)\)", text):
            assert (page_of_a_folder.parent / link).exists(), link
    output = readme.run(page, package)
    assert readme.same(output, page.output), output


def test_two_packages_never_both_have_a_step_called_echo(tmp_path: Path) -> None:
    repository = layout(tmp_path)
    for name in ("one", "two"):
        assert (
            run(sys.executable, "scripts/new.py", "package", name, cwd=repository).returncode == 0
        )
    names = {p.name for p in (repository / "packages").glob("*/src/*/*_echo.py")}
    assert names == {"one_echo.py", "two_echo.py"}


def test_bad_names_and_existing_ones_are_refused(tmp_path: Path) -> None:
    repository = layout(tmp_path)
    script = "scripts/new.py"
    assert run(sys.executable, script, "package", "Bad-Name", cwd=repository).returncode == 2
    assert run(sys.executable, script, "step", "nothing", "x", cwd=repository).returncode == 1
    assert run(sys.executable, script, "package", "demo", cwd=repository).returncode == 0
    assert run(sys.executable, script, "package", "demo", cwd=repository).returncode == 1
    assert run(sys.executable, script, "step", "demo", "demo_echo", cwd=repository).returncode == 1


def test_a_step_for_a_package_without_the_table_writes_no_file(tmp_path: Path) -> None:
    repository = layout(tmp_path)
    script = "scripts/new.py"
    assert run(sys.executable, script, "package", "demo", cwd=repository).returncode == 0
    package = repository / "packages" / "demo"
    (package / "pyproject.toml").write_text('[project]\nname = "skein-steps-demo"\n')
    assert run(sys.executable, script, "step", "demo", "sum_up", cwd=repository).returncode == 1
    assert not list(package.rglob("*sum_up.py"))


def test_the_workflow_is_valid_yaml_and_runs_make_check() -> None:
    workflow = yaml.safe_load((ROOT / ".github" / "workflows" / "ci.yml").read_text())
    steps = workflow["jobs"]["check"]["steps"]
    assert any(step.get("run") == "make check" for step in steps)
