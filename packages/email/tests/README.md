# `packages/email/tests`

The tests of [`skein-steps-email`](../README.md). Each runs a flow in a small project in a temporary folder, with the fake of the `email` driver. No message is sent.

## Contents

| File | What it is |
|---|---|
| [conftest.py](conftest.py) | The project and the fake mail server |
| [test_send_email.py](test_send_email.py) | `send_email`, and what all steps share: empty parts, addresses, `ONCE`, a dry run |
| [test_send_email_with_files.py](test_send_email_with_files.py) | `send_email_with_files` |
| [test_send_email_text.py](test_send_email_text.py) | `send_email_text` |
| [test_send_email_text_with_files.py](test_send_email_text_with_files.py) | `send_email_text_with_files` |
| [test_safety.py](test_safety.py) | Each step, and whether it is safe to repeat |

## Rules here

No network and no key. The answers come from `fake(Email, answers=...)`.

## Test

```console
uv run pytest packages/email -q
```
