"""Tests of `forecast` (T10.6)."""

from __future__ import annotations

import json
from typing import Any

from skein.testing import fake
from skein_drivers_forecast import Forecast

COLUMN = '    """\n    {}\n    """\n'
LINE = "  WHEN the next 2 values of {line} are forecast\n    AS [f]\n"
ANSWER = {
    "quantiles": {0.1: [1.0, 2.0], 0.5: [3.0, 4.0], 0.9: [5.0, 6.0]},
    "horizon": 2,
    "model": "fake-forecast",
}


ROWS_STEP = """
from skein import File, Result, Rows, given


@given(
    "the rows of {source:file}",
    drivers={"files": ["index"]},
    outputs={"rows": Rows},
    dry_outputs={
        "rows": Rows(
            source="r", index=File("i"), count=0, format="jsonl", size=0, mtime_ns=0, sha256=""
        )
    },
)
def rows_of(ctx, source: File) -> Result:
    found = ctx.drivers.files.index(str(source.path), str(ctx.workdir / "index"))
    return Result(0, outputs={"rows": Rows.from_json({"$type": "Rows", **found})})
"""


def setup(project: Any) -> None:
    config = project.root / "skein.toml"
    config.write_text(
        config.read_text() + '\n[drivers.forecast]\nuse = "fake:fixtures/forecast.yaml"\n'
        'contract = "skein_drivers_forecast:Forecast"\n'
    )
    project.write("fixtures/forecast.yaml", "answers: {}\n")


def run(project: Any, body: str, answer: Any = ANSWER, **options: Any) -> tuple[Any, Any]:
    setup(project)
    driver = fake(Forecast, answers={"forecast": answer})
    return project.run(body, drivers={"forecast": driver}, **options), driver


def sent(driver: Any) -> dict[str, Any]:
    [(name, arguments)] = driver.calls
    assert name == "forecast"
    return dict(arguments)


def test_forecast_a_list_reaches_the_driver_and_the_quantiles_map_to_the_outputs(
    project: Any,
) -> None:
    body = LINE.format(line="{input.series}")
    result, driver = run(project, body, inputs={"series": [1, 2.5, 3]})
    assert result.status == "passed", result.explain()
    arguments = sent(driver)
    assert arguments["series"] == [1.0, 2.5, 3.0] and arguments["horizon"] == 2
    assert tuple(arguments["quantiles"]) == (0.1, 0.5, 0.9)
    outputs = result.outputs("f")
    assert outputs["median"] == [3.0, 4.0]
    assert outputs["low"] == [1.0, 2.0] and outputs["high"] == [5.0, 6.0]
    assert outputs["model"] == "fake-forecast"
    written = (result.dir / outputs["file"]["$file"]).read_text().splitlines()
    assert [json.loads(line) for line in written] == [
        {"step": 1, "0.1": 1.0, "0.5": 3.0, "0.9": 5.0},
        {"step": 2, "0.1": 2.0, "0.5": 4.0, "0.9": 6.0},
    ]


def test_forecast_a_column_of_a_csv_file_reaches_the_driver_as_numbers(project: Any) -> None:
    project.write("data/s.csv", 'day,note,sales\n1,"two\nlines",10\n2,b,11.5\n')
    body = "  WHEN the next 2 values of {input.data} are forecast\n" + COLUMN.format("sales")
    body += "    AS [f]\n"
    result, driver = run(project, body, inputs={"data": "data/s.csv"})
    assert result.status == "passed", result.explain()
    assert sent(driver)["series"] == [10.0, 11.5]


def test_forecast_a_jsonl_file_of_records_or_numbers(project: Any) -> None:
    project.write("data/r.jsonl", '{"sales": 7}\n{"sales": 8}\n')
    project.write("data/n.jsonl", "4\n5\n")
    for path, suffix, numbers in (
        ("data/r.jsonl", COLUMN.format("sales"), [7.0, 8.0]),
        ("data/n.jsonl", "", [4.0, 5.0]),
    ):
        setup_done = (project.root / "fixtures" / "forecast.yaml").exists()
        if not setup_done:
            setup(project)
        driver = fake(Forecast, answers={"forecast": ANSWER})
        result = project.run(
            f"  WHEN the next 2 values of {{input.data}} are forecast\n{suffix}    AS [f]\n",
            drivers={"forecast": driver},
            inputs={"data": path},
        )
        assert result.status == "passed", result.explain()
        assert sent(driver)["series"] == numbers


def test_forecast_a_file_of_one_column_needs_no_column(project: Any) -> None:
    project.write("data/one.csv", "sales\n1\n2\n")
    body = LINE.format(line="{input.data}")
    result, driver = run(project, body, inputs={"data": "data/one.csv"})
    assert result.status == "passed", result.explain()
    assert sent(driver)["series"] == [1.0, 2.0]


def test_forecast_indexed_rows(project: Any) -> None:
    project.write("data/s.csv", "sales\n1\n2\n3\n")
    body = (
        "  GIVEN the rows of data/s.csv\n    AS [s]\n"
        "  WHEN the next 2 values of {s.rows} are forecast\n    AS [f]\n"
    )
    project.add_step(ROWS_STEP)
    result, driver = run(project, body)
    assert result.status == "passed", result.explain()
    assert sent(driver)["series"] == [1.0, 2.0, 3.0]


def test_forecast_a_non_number_fails_naming_its_position(project: Any) -> None:
    body = LINE.format(line="{input.series}")
    result, driver = run(project, body, inputs={"series": [1, "x", 3]})
    assert result.status == "failed"
    assert "position 2" in result.explain() and "'x'" in result.explain()
    assert driver.calls == []


def test_forecast_a_blank_cell_fails_naming_its_row(project: Any) -> None:
    project.write("data/s.csv", "day,sales\n1,3\n2,\n")
    body = "  WHEN the next 2 values of {input.data} are forecast\n" + COLUMN.format("sales")
    body += "    AS [f]\n"
    result, driver = run(project, body, inputs={"data": "data/s.csv"})
    assert result.status == "failed" and "row 2" in result.explain(), result.explain()
    assert driver.calls == []


def test_forecast_clear_failures(project: Any) -> None:
    project.write("data/two.csv", "day,sales\n1,3\n")
    project.write("data/empty.csv", "sales\n")
    setup(project)
    for path, suffix, words in (
        ("data/two.csv", "", "name the column"),
        ("data/two.csv", COLUMN.format("price"), "row 1 has no column 'price'"),
        ("data/empty.csv", "", "the series is empty"),
    ):
        driver = fake(Forecast, answers={"forecast": ANSWER})
        result = project.run(
            f"  WHEN the next 2 values of {{input.data}} are forecast\n{suffix}    AS [f]\n",
            drivers={"forecast": driver},
            inputs={"data": path},
        )
        assert result.status == "failed" and words in result.explain(), result.explain()
        assert driver.calls == []


def test_forecast_an_answer_without_a_quantile_or_of_a_wrong_length_fails(project: Any) -> None:
    body = LINE.format(line="{input.series}")
    setup(project)
    missing = {**ANSWER, "quantiles": {0.5: [1.0, 2.0]}}
    short = {**ANSWER, "quantiles": {0.1: [1.0], 0.5: [1.0], 0.9: [1.0]}}
    for answer in (missing, short):
        driver = fake(Forecast, answers={"forecast": answer})
        result = project.run(body, drivers={"forecast": driver}, inputs={"series": [1]})
        assert result.status == "failed" and "quantile 0.1" in result.explain(), result.explain()
