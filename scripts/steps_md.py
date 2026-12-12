"""Write `STEPS.md`: `skein catalog --format md` of a project that uses both packages.

    uv run python scripts/steps_md.py          # rewrite STEPS.md
    uv run python scripts/steps_md.py --check  # exit 1 when STEPS.md is out of date

The project is made in a temporary folder, with the three drivers bound as in the example,
so that the catalog can say which steps are safe.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOML = """[skein]
features = "features/"

[use]
steps = ["skein-steps-data", "skein-steps-ai"]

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
"""


def catalog() -> str:
    """The Markdown catalog of both packages."""
    with tempfile.TemporaryDirectory() as folder:
        project = Path(folder)
        (project / "skein.toml").write_text(TOML, encoding="utf-8")
        (project / "fixtures").mkdir()
        (project / "fixtures" / "model.yaml").write_text("answers: {}\n", encoding="utf-8")
        (project / "fixtures" / "speech.yaml").write_text("answers: {}\n", encoding="utf-8")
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
