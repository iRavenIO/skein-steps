# `skein_steps_mcp`

The importable code of the package [`skein-steps-mcp`](../../README.md).

## Contents

| File | What it is |
|---|---|
| [list_tools.py](list_tools.py) | Step `GIVEN the tools of the server` |
| [read_tool.py](read_tool.py) | Step `GIVEN the tool {name} is read` |
| [call_tool.py](call_tool.py) | Step `WHEN the tool {name} is called` |
| [arguments.py](arguments.py) | Shared code: the arguments from a doc string or a table |
| [calling.py](calling.py) | Shared code: the call, and the outputs made from its answer |
| [\_\_init\_\_.py](__init__.py) | The package, its `SKEIN_INTERFACE` and its version |
| [py.typed](py.typed) | Says that the package ships type hints |

## Dependencies

`skein-core`, the contract `Mcp` of `skein-drivers-mcp`, and PyYAML.

## Rules here

- One step per module, registered in [pyproject.toml](../../pyproject.toml) under `[project.entry-points."skein.steps"]`.
- `read_tool` uses `call_read` only, so it stays safe to repeat.
- After the call, a step does not fail on what the server sent.

## Test

```console
uv run pytest packages/mcp -q
uv run skein lint packages/mcp
```
