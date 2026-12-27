# `scripts`

Three tools for people who work on this repository. None is part of a package.

## Contents

| File | What it is |
|---|---|
| [new.py](new.py) | Makes a step package, or a step with its test, from [templates/package](../templates/package/README.md) |
| [readme.py](readme.py) | Runs the flow at the top of a README in an empty folder, and writes its output into the page |
| [steps_md.py](steps_md.py) | Writes [STEPS.md](../STEPS.md) from `skein catalog` of a temporary project with every driver bound |

## How to use it

From the repository root:

```console
uv run python scripts/new.py package <package>
uv run python scripts/new.py step <package> <step>
uv run python scripts/readme.py packages/data    # the output in its README, from a run
uv run python scripts/steps_md.py            # rewrite STEPS.md
uv run python scripts/steps_md.py --check    # exit 1 when STEPS.md is out of date
```

Names are lower case letters, digits and underscores. `new.py step` also registers the step in the package's `pyproject.toml`.

## Dependencies

`new.py` uses only the standard library and reads the template. `readme.py` and `steps_md.py` need the installed packages and drivers (`uv sync --all-extras`).

## Rules here

- Create packages and steps with `new.py`, not by hand, so they start correct.
- `new.py` replaces exact strings of the template. If you change the template, run its test.

## Test

```console
uv run pytest tests/test_new.py tests/test_readmes.py tests/test_steps_md.py -q
```
