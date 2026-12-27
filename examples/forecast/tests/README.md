# `tests`

`test_forecast_example.py` copies the project and runs both flows: on the fake driver, and with the stand-in model as a service on a free port. It also checks that the table for Timestral in the README of the example fits a plan. No test loads a real model.

```console
uv run pytest examples/forecast -q
```
