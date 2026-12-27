# `flows`

The flow files of the example: each one is a plan that `skein run` executes.

## Contents

| File | What it is |
|---|---|
| [triage.skein](triage.skein) | All rows in one step: count, classify, compare with the labels, judge |
| [triage-each.skein](triage-each.skein) | One ticket per pass |
| [triage-small.skein](triage-small.skein) | The first six tickets, for a cheap run on a real model |
| [answer.skein](answer.skein) | Six sampled tickets answered from the help pages in [docs/](../docs), then judged |
| [triage-v040.skein](triage-v040.skein) | Screen, classify, answer and judge each ticket with two models; escalate the doubtful ones |
| [triage-similar.skein](triage-similar.skein) | The three past tickets most like each new one |
| [triage-large.skein](triage-large.skein) | A large file in passes of 500 rows, joined into one file |

## How to use it

From `examples/ticket-triage`, without a key:

```console
uv run skein run flows/triage.skein
uv run skein run flows/triage-each.skein --input tickets=data/tickets.csv
uv run skein run flows/answer.skein --input tickets=data/tickets.csv --driver model=fake:fixtures/model-answer.yaml
uv run skein run flows/triage-v040.skein --input tickets=data/tickets-v040.csv
uv run skein run flows/triage-similar.skein --input tickets=data/tickets-small.csv --driver model=fixtures.word_model:WordModel
uv run skein run flows/triage.skein --dry-run
```

Two flows do not run on the default fake model, whose answers are scripted for `tickets.csv`:

- `triage-small.skein` fails on it. Run it on a real model ([config/drivers/](../config/drivers/README.md)).
- `triage-large.skein` needs a real model and a large file. To make a file of 2,000 tickets:

  ```console
  awk -F, 'BEGIN{print "id,text"; for(i=1;i<=2000;i++) print i",The app stops when I open it."}' > data/big.csv
  uv run skein run flows/triage-large.skein --input tickets=data/big.csv --driver model=skein_drivers_model.openai:OpenAIModel
  ```

  This makes one paid call per row.

## Dependencies

The steps of [steps/](../steps/README.md) and of both packages; the data in [data/](../data/README.md), [docs/](../docs) and [fixtures/](../fixtures/README.md).

## Rules here

The tests run these files as they are. A change to a line may need a new scripted answer.

## Test

```console
uv run pytest examples/ticket-triage -q
```
