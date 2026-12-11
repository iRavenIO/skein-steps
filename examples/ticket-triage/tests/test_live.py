"""One run of the small feature on a real model. Deselected by default; run it with `-m live`
and `SKEIN_DRIVERS__MODEL__API_KEY` and `SKEIN_DRIVERS__MODEL__MODEL` set."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest
from skein import Skein

EXAMPLE = Path(__file__).parent.parent

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(
        not (
            os.environ.get("SKEIN_DRIVERS__MODEL__API_KEY")
            and os.environ.get("SKEIN_DRIVERS__MODEL__MODEL")
        ),
        reason="SKEIN_DRIVERS__MODEL__API_KEY and SKEIN_DRIVERS__MODEL__MODEL are not set",
    ),
]


def test_the_small_feature_on_openai(tmp_path: Path) -> None:
    root = tmp_path / "ticket-triage"
    shutil.copytree(
        EXAMPLE, root, ignore=shutil.ignore_patterns("__pycache__", ".runs", "logs", "tests")
    )
    engine = Skein(root, drivers={"model": "skein_drivers_model.openai:OpenAIModel"})
    result = engine.run(root / "features" / "triage-small.feature", executor="inline")
    assert result.status == "passed", result.explain()
    assert result.outputs("triage")["rows"] == 6
    assert result.context is not None
    assert result.context.metrics["model_calls"] == 7  # six rows and the judge
    print("metrics:", result.context.metrics)
