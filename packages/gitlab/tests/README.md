# `packages/gitlab/tests`

The tests of [`skein-steps-gitlab`](../README.md). Each runs a flow in a small project in a temporary folder, with the fake of the `gitlab` driver. Nothing is sent.

## Contents

| File | What it is |
|---|---|
| [conftest.py](conftest.py) | The project, the fake GitLab, and a run with the variables of a CI job |
| `test_<step>.py` | One file for each step |
| [test_changing.py](test_changing.py) | What all steps that change something share: one try, no commands in a text, nothing in a dry run |
| [test_dry_run.py](test_dry_run.py) | The steps that only read also run in a dry run |
| [test_safety.py](test_safety.py) | Each step, and whether it is safe to repeat |

## Rules here

No network and no token. The answers come from `ScriptedGitLab`, the fake of the driver. The tests of the start steps read the table `[inputs.env]` from the README of the package, so the README cannot be wrong about the names.

## Test

```console
uv run pytest packages/gitlab -q
```
