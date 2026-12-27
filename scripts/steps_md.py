"""Write `STEPS.md`: `skein catalog --format md` of a project that uses every package.

    uv run python scripts/steps_md.py          # rewrite STEPS.md
    uv run python scripts/steps_md.py --check  # exit 1 when STEPS.md is out of date

The project is made in a temporary folder, with every driver bound,
so that the catalog can say which steps are safe.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOML = """[skein]
flows = "flows/"

[use]
steps = [
  "skein-steps-data",
  "skein-steps-ai",
  "skein-steps-http",
  "skein-steps-email",
  "skein-steps-mcp",
  "skein-steps-slack",
  "skein-steps-jira",
  "skein-steps-gitlab",
  "skein-steps-github",
]

[drivers.files]
use = "skein_drivers_files:LocalFiles"

[drivers.model]
use = "fake:fixtures/model.yaml"
contract = "skein_drivers_model:Model"

[drivers.search]
use = "skein_drivers_search.local:LocalSearch"

[drivers.speech]
use = "fake:fixtures/speech.yaml"
contract = "skein_drivers_model:Speech"

[drivers.decide]
use = "fake:fixtures/decide.yaml"
contract = "skein_drivers_decide:Decide"

[drivers.forecast]
use = "fake:fixtures/forecast.yaml"
contract = "skein_drivers_forecast:Forecast"

[drivers.vectors]
use = "fake:fixtures/vectors.yaml"
contract = "skein_drivers_vectors:Vectors"

[drivers.http]
use = "fake:fixtures/http.yaml"
contract = "skein_drivers_http:Http"

[drivers.email]
use = "fake:fixtures/email.yaml"
contract = "skein_drivers_email:Email"

[drivers.mcp]
use = "fake:fixtures/mcp.yaml"
contract = "skein_drivers_mcp:Mcp"

[drivers.slack]
use = "fake:fixtures/slack.yaml"
contract = "skein_drivers_slack:Slack"

[drivers.jira]
use = "fake:fixtures/jira.yaml"
contract = "skein_drivers_jira:Jira"

[drivers.gitlab]
use = "fake:fixtures/gitlab.yaml"
contract = "skein_drivers_gitlab:GitLab"

[drivers.github]
use = "fake:fixtures/github.yaml"
contract = "skein_drivers_github:GitHub"
"""


def catalog() -> str:
    """The Markdown catalog of every package."""
    with tempfile.TemporaryDirectory() as folder:
        project = Path(folder)
        (project / "skein.toml").write_text(TOML, encoding="utf-8")
        (project / "fixtures").mkdir()
        for name in (
            "model",
            "speech",
            "decide",
            "forecast",
            "vectors",
            "http",
            "email",
            "mcp",
            "slack",
            "jira",
            "gitlab",
            "github",
        ):
            script = project / "fixtures" / f"{name}.yaml"
            script.write_text("answers: {}\n", encoding="utf-8")
        skein = Path(sys.executable).parent / "skein"
        done = subprocess.run(
            [str(skein), "catalog", "--format", "md"],
            cwd=project,
            capture_output=True,
            text=True,
            check=False,
        )
    if done.returncode != 0:
        raise SystemExit(done.stderr or done.stdout)
    return done.stdout


def main(argv: list[str]) -> int:
    target = ROOT / "STEPS.md"
    text = catalog()
    if "--check" in argv:
        if not target.is_file() or target.read_text(encoding="utf-8") != text:
            print(
                "STEPS.md is out of date: run `uv run python scripts/steps_md.py`", file=sys.stderr
            )
            return 1
        return 0
    target.write_text(text, encoding="utf-8")
    print(f"wrote {target.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
