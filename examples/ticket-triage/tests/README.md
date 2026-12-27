# `tests`

The tests of the ticket-triage example. They copy the project to a temporary folder and run its flows.

## Contents

| File | What it is |
|---|---|
| [test_triage.py](test_triage.py) | The first flows on fakes, and their documented commands |
| [test_answer.py](test_answer.py) | Grounded answers, the sample of six tickets and the result cache |
| [test_triage_large.py](test_triage_large.py) | 20,000 rows in 40 passes, with a crash and a resume |
| [test_triage_similar.py](test_triage_similar.py) | The similar past tickets, with `WordModel` and `MemoryVectors` |
| [test_triage_v040.py](test_triage_v040.py) | `triage-v040.skein`: its command, the export, escalations and the failure allowance |
| [test_live.py](test_live.py) | `triage-small.skein` on a real model. Marked `live` |

## How to use it

```console
uv run pytest examples/ticket-triage -q
uv run pytest examples/ticket-triage/tests/test_triage.py -q    # one file
```

## Dependencies

The example, both step packages, the core's `skein` command and the drivers.

## Rules here

- No network and no key, except tests marked `live`.
- A live test costs money. It is off by default and is skipped without `SKEIN_DRIVERS__MODEL__API_KEY` and `SKEIN_DRIVERS__MODEL__MODEL`:

  ```console
  uv run pytest examples/ticket-triage -m live -q -rs
  ```

## Not finished

The live test has not been run in this repository.
