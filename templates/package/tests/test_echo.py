import shutil
from pathlib import Path

from skein.testing import run_feature

# The step's own file, copied into a project's steps/ folder: the test needs no installed package.
STEP = Path(__file__).parent.parent / "src" / "skein_steps_example" / "echo.py"

FEATURE = """Feature: Echo
  Scenario: Main
    Then echo hello
"""


def test_echo_gives_the_text_back(tmp_path: Path) -> None:
    (tmp_path / "steps").mkdir()
    shutil.copy(STEP, tmp_path / "steps" / STEP.name)
    (tmp_path / "skein.toml").write_text('[use]\nsteps = ["steps/"]\n')
    (tmp_path / "echo.feature").write_text(FEATURE)
    result = run_feature(tmp_path / "echo.feature")
    assert result.status == "passed"
    assert result.outputs("echo")["text"] == "hello"
