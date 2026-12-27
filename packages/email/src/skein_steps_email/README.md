# `skein_steps_email`

The importable code of the package [`skein-steps-email`](../../README.md).

## Contents

| File | What it is |
|---|---|
| [send_email.py](send_email.py) | Step `THEN the email {body} is sent to {to} with subject {subject}` |
| [send_email_with_files.py](send_email_with_files.py) | The same, `… with the files {files:files}` |
| [send_email_text.py](send_email_text.py) | Step `THEN the email is sent to {to} with subject {subject}`, with the message as the doc string |
| [send_email_text_with_files.py](send_email_text_with_files.py) | The same, `… with the files {files:files}` |
| [sending.py](sending.py) | Shared code: the natural key, the texts of the catalog, and the call |
| [\_\_init\_\_.py](__init__.py) | The package, its `SKEIN_INTERFACE` and its version |
| [py.typed](py.typed) | Says that the package ships type hints |

## Dependencies

`skein-core` and the contract `Email` of `skein-drivers-email`.

## Rules here

- One step per module, registered in [pyproject.toml](../../pyproject.toml) under `[project.entry-points."skein.steps"]`.
- One line sends one message to one address. The driver checks the address.
- Every step has the natural key `{to} {subject}`.

## Test

```console
uv run pytest packages/email -q
uv run skein lint packages/email
```
