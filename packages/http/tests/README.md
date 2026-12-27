# `packages/http/tests`

The tests of [`skein-steps-http`](../README.md). Each runs a flow in a small project in a temporary folder, with the fake of the `http` driver.

## Contents

| File | What it is |
|---|---|
| [conftest.py](conftest.py) | The project, the fake service, and the checks that all sending steps share |
| [test_get_response.py](test_get_response.py) | `get_response`, and the outputs that every step gives |
| [test_send_post.py](test_send_post.py) | `send_post`, also with `ONCE` |
| [test_send_put.py](test_send_put.py) | `send_put` |
| [test_send_patch.py](test_send_patch.py) | `send_patch` |
| [test_send_delete.py](test_send_delete.py) | `send_delete` |
| [test_delete_address.py](test_delete_address.py) | `delete_address` |
| [test_safety.py](test_safety.py) | Each step, and whether it is safe to repeat |

## Rules here

No network and no key. The answers come from `fake(Http, answers=...)`.

## Test

```console
uv run pytest packages/http -q
```
