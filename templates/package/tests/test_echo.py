from pathlib import Path

from skein.testing import run_feature

FEATURE = """Feature: Echo
  Scenario: Main
    Then echo "hello"
"""


def test_echo_gives_the_text_back(tmp_path: Path) -> None:
    (tmp_path / "skein.toml").write_text('[use]\nsteps = ["skein-steps-example"]\n')
    (tmp_path / "echo.feature").write_text(FEATURE)
    result = run_feature(tmp_path / "echo.feature")
    assert result.status == "passed"
    assert result.outputs("echo")["text"] == "hello"
