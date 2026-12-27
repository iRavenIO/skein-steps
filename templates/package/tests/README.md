# `templates/package/tests`

The tests of [`skein-steps-example`](../README.md). Each copies a step file into the `steps/` folder of a temporary project and runs a flow, so it needs no installed package.

## Contents

| File | What it is |
|---|---|
| [test_echo.py](test_echo.py) | `echo` |

## Rules here

- No network and no key. Use fake drivers.
- Test each outcome of a step, one flow run, and a dry run when the step has `dry_outputs`.

## Test

```console
uv run pytest templates -q
```
