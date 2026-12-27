"""`WHEN the next {horizon:int} values of {series:json} are forecast`: how a series goes on."""

from __future__ import annotations

import math
from collections.abc import Iterable
from typing import Any

from skein import File, Result, Rows, when

QUANTILES = (0.1, 0.5, 0.9)
PARAMS = {
    "horizon": "How many steps ahead.",
    "series": (
        "A reference to the past values: a list of numbers, a CSV or JSONL file (a `File` or "
        "its path), or indexed rows."
    ),
}
DRIVERS = {"forecast": ["forecast"], "files": ["rows", "slice", "writer"]}
OUTPUTS: dict[str, Any] = {
    "median": list[float],
    "low": list[float],
    "high": list[float],
    "file": File,
    "model": str,
}
DRY_OUTPUTS: dict[str, Any] = {
    "median": [],
    "low": [],
    "high": [],
    "file": File("forecast.jsonl"),
    "model": "",
}
RULES = {"horizon": "required|int|min:1"}


class _Bad(Exception):
    pass


@when(
    "the next {horizon:int} values of {series:json} are forecast",
    params=PARAMS,
    examples=["WHEN the next 14 values of {input.sales} are forecast"],
    drivers=DRIVERS,
    rules=RULES,
    outputs=OUTPUTS,
    dry_outputs=DRY_OUTPUTS,
)
def forecast(ctx: Any, horizon: int, series: Any, text: str = "") -> Result:
    """Forecast the next values of a series with the `forecast` driver. The series has equal
    steps in time, oldest first. The doc string, when there is one, is the name of the column
    that holds the numbers in a file or rows. `median` is the 0.5 quantile, `low` the 0.1
    quantile and `high` the 0.9 quantile; `file` has one line per step ahead with every
    quantile."""
    try:
        numbers = _series(ctx, series, text.strip())
    except _Bad as error:
        return Result.fail(str(error))
    found = ctx.drivers.forecast.forecast(numbers, horizon, quantiles=QUANTILES)
    for quantile in QUANTILES:
        if len(found.quantiles.get(quantile, ())) != horizon:
            return Result.fail(
                f"the forecast driver did not give {horizon} values for quantile {quantile}"
            )
    low, median, high = ([float(v) for v in found.quantiles[q]] for q in QUANTILES)
    target = ctx.workdir / "forecast.jsonl"
    with ctx.drivers.files.writer(str(target)) as out:
        for step in range(horizon):
            line: dict[str, Any] = {"step": step + 1}
            line.update({str(q): float(values[step]) for q, values in found.quantiles.items()})
            out.write(line)
    ctx.log.info("series forecast", values=len(numbers), horizon=horizon, model=found.model)
    return Result(
        0,
        outputs={
            "median": median,
            "low": low,
            "high": high,
            "file": File(target),
            "model": found.model,
        },
    )


def _series(ctx: Any, series: Any, column: str) -> list[float]:
    """The numbers of the series. A forecast needs the whole series, so it is held in memory."""
    items: Iterable[Any]
    word = "row"
    if isinstance(series, Rows):
        items = ctx.drivers.files.slice(series.to_json(), 0, series.count)
    elif isinstance(series, File | str):
        path = series.path if isinstance(series, File) else series
        items = ctx.drivers.files.rows(str(path))
    elif isinstance(series, list):
        if column:
            raise _Bad("a list has no column; leave out the doc string")
        items, word = series, "position"
    else:
        raise _Bad("the series is a list of numbers, a CSV or JSONL file, or indexed rows")
    numbers = []
    for place, item in enumerate(items, 1):
        where = f"{word} {place}"
        value = item if word == "position" else _cell(item, column, where)
        numbers.append(_number(value, where))
    if not numbers:
        raise _Bad("the series is empty")
    return numbers


def _cell(item: Any, column: str, where: str) -> Any:
    if not isinstance(item, dict):
        if column:
            raise _Bad(f"{where} has no column {column!r}")
        return item
    if column:
        if column not in item:
            raise _Bad(f"{where} has no column {column!r}")
        return item[column]
    if len(item) != 1:
        raise _Bad(f"{where} has {len(item)} columns; name the column in the doc string")
    return next(iter(item.values()))


def _number(value: Any, where: str) -> float:
    """CSV cells are text, so a text that reads as a number counts."""
    if isinstance(value, int | float | str) and not isinstance(value, bool):
        try:
            number = float(value)
        except (ValueError, OverflowError):
            pass
        else:
            if math.isfinite(number):
                return number
    raise _Bad(f"the series: {where} is {value!r}, not a finite number")
