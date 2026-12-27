# `skein_steps_example`

The importable code of the package [`skein-steps-example`](../../README.md).

## Contents

| File | What it is |
|---|---|
| [echo.py](echo.py) | Step `THEN echo {text}` |
| [\_\_init\_\_.py](__init__.py) | The package, its `SKEIN_INTERFACE` and its version |
| [py.typed](py.typed) | Says that the package ships type hints |

## Dependencies

`skein-core`.

## Rules here

- One step per module, registered in [pyproject.toml](../../pyproject.toml) under `[project.entry-points."skein.steps"]`. `uv run python scripts/new.py step <package> <step>` makes one and registers it.
- Code that several steps share goes in a module without a step.
- A step reaches the outside only through `ctx.drivers`, and declares each capability it calls.

## Test

```console
uv run pytest templates -q
uv run skein lint templates/*
```
