# `skein_steps_http`

The importable code of the package [`skein-steps-http`](../../README.md).

## Contents

| File | What it is |
|---|---|
| [get_response.py](get_response.py) | Step `GIVEN the response of GET {url}` |
| [send_post.py](send_post.py) | Step `WHEN {body:any} is sent with POST to {url}` |
| [send_put.py](send_put.py) | Step `WHEN {body:any} is sent with PUT to {url}` |
| [send_patch.py](send_patch.py) | Step `WHEN {body:any} is sent with PATCH to {url}` |
| [send_delete.py](send_delete.py) | Step `WHEN {body:any} is sent with DELETE to {url}` |
| [delete_address.py](delete_address.py) | Step `WHEN a DELETE is sent to {url}` |
| [answers.py](answers.py) | Shared code: the outputs of every step, made from the answer |
| [sending.py](sending.py) | Shared code: the headers of the doc string, the check of a body, and the request |
| [\_\_init\_\_.py](__init__.py) | The package, its `SKEIN_INTERFACE` and its version |
| [py.typed](py.typed) | Says that the package ships type hints |

## Dependencies

`skein-core`, the contract `Http` of `skein-drivers-http`, and PyYAML for the headers.

## Rules here

- One step per module, registered in [pyproject.toml](../../pyproject.toml) under `[project.entry-points."skein.steps"]`.
- A step declares the one capability it calls, so the core knows whether it is safe to repeat.
- After the request, a step does not fail on what the service sent.

## Test

```console
uv run pytest packages/http -q
uv run skein lint packages/http
```
