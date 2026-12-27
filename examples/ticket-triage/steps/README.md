# `steps`

The steps that belong to this project only. `skein.toml` loads this folder with `steps = ["steps/", ...]`, beside the two packages.

## Contents

| File | What it is |
|---|---|
| [answer.py](answer.py) | `WHEN the answer to {text} is written from {passages:file}`: a model writes an answer from the help pages only |
| [record_ticket.py](record_ticket.py) | `THEN ticket {number} is recorded as {status} for {label}`: one JSON row per ticket |
| [report_tickets.py](report_tickets.py) | `THEN a report on {rows:file} is written`: tickets per status and per team |
| [_areas.py](_areas.py) | Which team handles which label. Shared code, not a step |

## How to use it

```console
cd examples/ticket-triage
uv run skein run flows/triage-v040.skein --input tickets=data/tickets-v040.csv
uv run skein export last exported/    # exported/rows.jsonl and exported/report.md
```

## Dependencies

- The core (`skein`). `answer.py` uses the `model` driver, `report_tickets.py` the `files` driver.
- `answer.skein` and `triage-v040.skein` use these steps.

## Rules here

- One step per file. A file whose name starts with `_` is not a step file.
- Logic of this problem lives here, not in a package ([docs/steps.md](../../../docs/steps.md#what-belongs-in-a-package)).

## Test

```console
uv run pytest examples/ticket-triage -q
```
