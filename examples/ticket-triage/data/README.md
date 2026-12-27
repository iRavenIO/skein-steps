# `data`

The input files of the example. All tickets, labels and help pages are invented.

## Contents

| File or folder | What it is | Used by |
|---|---|---|
| [tickets.csv](tickets.csv) | 24 tickets (`id`, `text`) | `triage.skein`, `triage-each.skein`, `answer.skein` |
| [labels.csv](labels.csv) | The right label of each of them (`id`, `label`) | `triage.skein` |
| [tickets-small.csv](tickets-small.csv) | Six tickets | `triage-small.skein` |
| [labels-small.csv](labels-small.csv) | Their right labels | `triage-small.skein` |
| [tickets-v040.csv](tickets-v040.csv) | Ten tickets of two companies (`id`, `Company`, `Subject`, `Issue`) | `triage-v040.skein` |
| `help/acme/` | Help pages of the company acme: `billing.md`, `crashes.md` | `triage-v040.skein` |
| `help/globex/` | Help pages of the company globex: `billing.md`, `languages.md` | `triage-v040.skein` |

The large flow reads `data/big.csv`, which is not in the repository. [flows/](../flows/README.md) shows how to make one.

## How to use it

Give a file to a flow with `--input`:

```console
cd examples/ticket-triage
uv run skein run flows/triage-each.skein --input tickets=data/tickets.csv
```

## Rules here

- `triage-v040.skein` indexes `data/help/*/*.md`, one folder per company. Every `.md` file in such a folder is a help page, so do not put a README in one.
- [fixtures/model.yaml](../fixtures/model.yaml) holds one answer per ticket of `tickets.csv`, in order. If you change the tickets, change the answers too.

## Test

```console
uv run pytest examples/ticket-triage/tests/test_triage.py -q
```
