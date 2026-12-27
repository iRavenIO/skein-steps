# `skein_steps_slack`

The importable code of the package [`skein-steps-slack`](../../README.md).

## Contents

| File | What it is |
|---|---|
| [post_message.py](post_message.py) | Step `THEN {text} is posted to the channel {channel}` |
| [reply_to_message.py](reply_to_message.py) | Step `THEN {text} is posted as a reply to {message:json}` |
| [upload_file.py](upload_file.py) | Step `THEN the file {file:file} is uploaded to the channel {channel}` |
| [read_messages.py](read_messages.py) | Step `GIVEN the messages of the channel {channel} since {time}` |
| [posting.py](posting.py) | Shared code: the outputs of a message, and the call that posts it |
| [\_\_init\_\_.py](__init__.py) | The package, its `SKEIN_INTERFACE` and its version |
| [py.typed](py.typed) | Says that the package ships type hints |

## Dependencies

`skein-core` and the contract `Slack` of `skein-drivers-slack`.

## Rules here

- One step per module, registered in [pyproject.toml](../../pyproject.toml) under `[project.entry-points."skein.steps"]`.
- Every text that is posted goes through `post`, which makes `&`, `<` and `>` harmless.
- A `ts` stays a text. As a number it loses digits.

## Test

```console
uv run pytest packages/slack -q
uv run skein lint packages/slack
```
