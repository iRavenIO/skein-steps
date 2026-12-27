# `flows`

Both flows forecast 14 values of the column `sales` (named in the doc string of the line) and return the file of the forecast. Give the past values with `--input daily=data/daily.csv`.

| File | Who forecasts |
|---|---|
| `forecast.skein` | the driver `forecast` of `skein.toml`, a fake |
| `local-model.skein` | the service `timestral` of `skein.toml`, a model that runs while the flow runs |
