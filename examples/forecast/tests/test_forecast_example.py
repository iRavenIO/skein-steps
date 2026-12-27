"""The forecast example runs on fakes (T10.6)."""

from __future__ import annotations

import csv
import json
import re
import shutil
from pathlib import Path

import pytest
from skein import Skein
from skein.testing import fake
from skein.testing.services import free_port
from skein_drivers_forecast import Forecast

EXAMPLE = Path(__file__).parent.parent


def test_the_feature_forecasts_14_days_and_returns_the_file(tmp_path: Path) -> None:
    root = tmp_path / "forecast"
    shutil.copytree(
        EXAMPLE, root, ignore=shutil.ignore_patterns("__pycache__", ".runs", "logs", "tests")
    )
    run = Skein(root).run(
        root / "flows" / "forecast.skein", {"daily": "data/daily.csv"}, executor="inline"
    )
    assert run.status == "passed", run.explain()
    assert run.dir is not None
    outputs = run.outputs("f")
    assert len(outputs["median"]) == 14 and outputs["model"] == "fake"
    lines = (run.dir / outputs["file"]["$file"]).read_text(encoding="utf-8").splitlines()
    assert [json.loads(line)["step"] for line in lines] == list(range(1, 15))


def test_the_series_of_the_file_reaches_the_driver(tmp_path: Path) -> None:
    root = tmp_path / "forecast"
    shutil.copytree(
        EXAMPLE, root, ignore=shutil.ignore_patterns("__pycache__", ".runs", "logs", "tests")
    )
    answer = {
        "quantiles": {q: [1.0] * 14 for q in (0.1, 0.5, 0.9)},
        "horizon": 14,
        "model": "fake",
    }
    driver = fake(Forecast, answers={"forecast": answer})
    run = Skein(root).run(
        root / "flows" / "forecast.skein",
        {"daily": "data/daily.csv"},
        executor="inline",
        driver_objects={"forecast": driver},
    )
    assert run.status == "passed", run.explain()
    [(_, sent)] = driver.calls
    assert len(sent["series"]) == 200 and sent["horizon"] == 14


# T11.9: the same line with a model that runs beside the run


@pytest.fixture
def local(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "forecast"
    shutil.copytree(
        EXAMPLE, root, ignore=shutil.ignore_patterns("__pycache__", ".runs", "logs", "tests")
    )
    monkeypatch.setenv("SKEIN_SERVICES__TIMESTRAL__PORT", str(free_port()))
    return root


def sales() -> list[float]:
    with (EXAMPLE / "data" / "daily.csv").open(encoding="utf-8") as file:
        return [float(row["sales"]) for row in csv.DictReader(file)]


def test_the_flow_starts_the_model_and_asks_it(local: Path) -> None:
    run = Skein(local).run(
        local / "flows" / "local-model.skein", {"daily": "data/daily.csv"}, executor="inline"
    )
    assert run.status == "passed", run.explain()
    assert run.dir is not None
    outputs = run.outputs("f")
    assert outputs["model"] == "last-week"
    assert outputs["median"] == sales()[-7:] * 2  # what the stand-in says
    assert all(low < high for low, high in zip(outputs["low"], outputs["high"], strict=True))
    service = json.loads((run.dir / "services" / "timestral" / "service.json").read_text())
    assert service["state"] == "stopped" and service["restarts"] == 0


def test_a_fake_takes_the_place_of_the_model(local: Path) -> None:
    answer = {
        "quantiles": {q: [1.0] * 14 for q in (0.1, 0.5, 0.9)},
        "horizon": 14,
        "model": "fake",
    }
    driver = fake(Forecast, answers={"forecast": answer})
    run = Skein(local).run(
        local / "flows" / "local-model.skein",
        {"daily": "data/daily.csv"},
        executor="inline",
        driver_objects={"timestral": driver},
    )
    assert run.status == "passed", run.explain()
    assert run.dir is not None
    assert len(driver.calls) == 1 and not (run.dir / "services" / "timestral").exists()


def test_a_dry_run_starts_no_model(local: Path) -> None:
    run = Skein(local).run(
        local / "flows" / "local-model.skein",
        {"daily": "data/daily.csv"},
        executor="inline",
        dry_run=True,
    )
    assert run.status == "passed", run.explain()
    assert run.dir is not None
    assert not (run.dir / "services" / "timestral").exists()


def test_the_settings_for_timestral_in_the_readme_are_valid(local: Path) -> None:
    """The plan checks them; no model is loaded and nothing is downloaded."""
    readme = (EXAMPLE / "README.md").read_text(encoding="utf-8")
    [table] = re.findall(r"```toml\n(\[services\.timestral\]\n.*?)```", readme, re.DOTALL)
    file = local / "skein.toml"
    before, _, _ = file.read_text(encoding="utf-8").partition("[services.timestral]")
    file.write_text(before + table, encoding="utf-8")
    plan = Skein(local).plan(local / "flows" / "local-model.skein", {"daily": "data/daily.csv"})
    assert plan.plan is not None and not plan.problems, plan.problems
    assert "mistralai/Timestral" in table and "revision" in table
