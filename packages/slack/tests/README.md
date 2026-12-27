# `packages/slack/tests`

The tests of [`skein-steps-slack`](../README.md). Each runs a flow in a small project in a temporary folder, with the fake of the `slack` driver. Nothing is sent.

## Contents

| File | What it is |
|---|---|
| [conftest.py](conftest.py) | The project and the fake Slack |
| [test_post_message.py](test_post_message.py) | `post_message`, also with `ONCE`, after a lost answer and in a dry run |
| [test_reply_to_message.py](test_reply_to_message.py) | `reply_to_message` |
| [test_upload_file.py](test_upload_file.py) | `upload_file` |
| [test_read_messages.py](test_read_messages.py) | `read_messages` |
| [test_safety.py](test_safety.py) | Each step, and whether it is safe to repeat |

## Rules here

No network and no token. The answers come from `ScriptedSlack`, the fake of the driver.

## Test

```console
uv run pytest packages/slack -q
```
