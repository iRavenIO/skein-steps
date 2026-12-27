# Step `forecast`

`WHEN the next {horizon:int} values of {series:json} are forecast`

Forecast the next values of a series with the `forecast` driver. The series has equal steps in time, oldest first. The doc string, when there is one, is the name of the column that holds the numbers in a file or rows. `median` is the 0.5 quantile, `low` the 0.1 quantile and `high` the 0.9 quantile; `file` has one line per step ahead with every quantile.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `horizon` | int | How many steps ahead. | required\|int\|min:1 |
| `series` | json | A reference to the past values: a list of numbers, a CSV or JSONL file (a `File` or its path), or indexed rows. |   |

## Outputs

| Name | Type |
|---|---|
| `median` | list[float] |
| `low` | list[float] |
| `high` | list[float] |
| `file` | File |
| `model` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `forecast`: `forecast`
- `files`: `rows`, `slice`, `writer`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"file": {"$file": "forecast.jsonl"}, "high": [], "low": [], "median": [], "model": ""}
```

## Examples

```skein
WHEN the next 14 values of {input.sales} are forecast
```

Package `skein-steps-ai` · interface 1
