# forecast

A Skein project that reads 200 days of sales from a CSV file and forecasts the next 14 days with `skein-steps-ai`.

| Path | What |
|---|---|
| [data/](data/README.md) | the past sales |
| [flows/](flows/README.md) | the same forecast twice: with a fake driver, and with a model beside the run |
| [week_model.py](week_model.py) | the stand-in for that model |
| [fixtures/](fixtures/README.md) | the answer of the fake forecast driver |
| [tests/](tests/README.md) | the test of the example |

## Run it

```console
uv sync --all-extras                 # in the repository that holds this folder
cd examples/forecast
skein run flows/forecast.skein --input daily=data/daily.csv
```

The run returns a JSONL file with one line per day ahead: `step`, `0.1`, `0.5` and `0.9`. The line also gives `median`, `low` (0.1), `high` (0.9) and `model`. With the quantile 0.9, nine of ten real values should be below it.

The numbers of the default run are scripted. They show how the parts fit, not how good a forecast is.

## A model on your own machine

`flows/local-model.skein` has the same line, with a model that starts with the run and stops with it:

```skein
  BACKGROUND:
    SERVE the forecasting model [timestral]
```

```console
skein run flows/local-model.skein --input daily=data/daily.csv
```

By default `[services.timestral]` in `skein.toml` is [week_model.py](week_model.py), a stand-in that says that the last week comes again. So the example downloads nothing.

For real forecasts, use Mistral's Timestral, with `skein-drivers-local`:

1. Read the licence. Skein does not ship the model: the service downloads it from Hugging Face. Companies above a certain revenue need a licence from Mistral ([skein-drivers docs/local.md](https://github.com/iRavenIO/skein-drivers/blob/main/docs/local.md#the-licence-of-timestral)).
2. Install what the model needs, as [docs/local.md](https://github.com/iRavenIO/skein-drivers/blob/main/docs/local.md#timestral) says: the extra `transformers`, and Mistral's package `timestral`.
3. Replace the table in `skein.toml`:

```toml
[services.timestral]
use = "skein_drivers_local:ModelServer"
ready_timeout = "10 min"     # the first start downloads the model, 21 MB
runner = "transformers"
model = "mistralai/Timestral-5M"
revision = "bdd20cfc15a3fea0e4cb5ccef37f8d3ca7aa335f"
```

The flow does not change. This table was planned here, but the real model was not run.

## Bind your own forecaster

Without a service, write a class that implements the `Forecast` contract:

```python
# drivers/repeat.py in your project
from skein_drivers_forecast import Forecast, ForecastResult


class RepeatLast(Forecast):
    """Every coming value is the last one."""

    def forecast(self, series, horizon, *, covariates=None, quantiles=(0.1, 0.5, 0.9)):
        values = next(iter(series.values())) if isinstance(series, dict) else series
        coming = [float(values[-1])] * horizon
        return ForecastResult({q: list(coming) for q in quantiles}, horizon, "repeat-last")
```

Then replace the binding in `skein.toml`:

```toml
[drivers.forecast]
use = "drivers.repeat:RepeatLast"
```

The flow does not change.
