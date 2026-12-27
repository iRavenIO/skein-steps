# `packages/mcp/tests`

The tests of [`skein-steps-mcp`](../README.md). Each runs a flow in a small project in a temporary folder, with the fake of the `mcp` driver.

## Contents

| File | What it is |
|---|---|
| [conftest.py](conftest.py) | The project and the fake server |
| [test_list_tools.py](test_list_tools.py) | `list_tools` |
| [test_call_tool.py](test_call_tool.py) | `call_tool`, and the arguments and outputs that `read_tool` has too |
| [test_read_tool.py](test_read_tool.py) | `read_tool` |
| [test_safety.py](test_safety.py) | Each step, and whether it is safe to repeat |

## Rules here

No network, no key and no server process. The answers come from `fake(Mcp, answers=...)`.

## Test

```console
uv run pytest packages/mcp -q
```
