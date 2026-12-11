# ticket-triage

A Skein project that reads support tickets from a CSV, asks a model to label each one, compares the labels with the right ones, and has a judge look at the result. It uses `skein-steps-data` and `skein-steps-ai`.

| Path | What |
|---|---|
| `data/tickets.csv`, `data/labels.csv` | 24 invented tickets (`id`, `text`) and their right labels |
| `fixtures/model.yaml` | the answers of the fake model (two are wrong on purpose) |
| `features/triage.feature` | all rows in one step: count, classify, compare, judge |
| `features/triage-each.feature` | one ticket per pass, for projects where each ticket takes several steps |
| `features/triage-small.feature` | the first six tickets, for a cheap run on a real model |
| `features/answer.feature`, `docs/`, `steps/answer.py` | grounded answers: tickets answered from six help pages |
| `config/drivers/model.yaml` | the settings of the real model (commented out) |

## Run it on fakes (no key, about a minute)

```console
uv sync --all-extras                 # in the repository that holds this folder
cd examples/ticket-triage
skein run features/triage.feature
skein run features/triage-each.feature --input tickets=data/tickets.csv
```

`evaluate` finds the two wrong labels: accuracy 22/24 for `label`, and a report with tickets 5 and 17.

## Run it on OpenAI

1. In `config/drivers/model.yaml` remove the `#` and replace the placeholder with a model name you may use.
2. Put the key in the environment (it is a secret and is read from nowhere else):

```console
export SKEIN_DRIVERS__MODEL__API_KEY=...
skein config model                   # shows every setting and where it came from
skein run features/triage-small.feature --driver model=skein_drivers_model.openai:OpenAIModel
```

Start with `triage-small.feature`: six tickets, seven calls. `skein run … --dry-run` plans the run and skips every step that calls a model.

## Where things are

- The files a run writes are in `.runs/<run-id>/steps/`; `skein runs` lists the runs and their ids.
- The run log is `logs/triage/<run-id>.jsonl`: one line per event, with the records of the drivers (at `debug`: `SKEIN_SERVICES__LOG__LEVEL=debug`).
- A run that stopped can be continued: `skein resume <run-id>`.

## Grounded answers

`features/answer.feature` answers tickets from the help pages in `docs/`. It indexes the pages once (`GIVEN the documents`), and for each ticket finds the three best passages (`retrieve`), has a model write the answer from them with the step of this project (`steps/answer.py`: what a good answer is belongs here, not in a package), and judges it. `SAMPLE 6` keeps a trial run short and cheap: the same six tickets every time.

```console
skein run features/answer.feature --input tickets=data/tickets.csv \
  --driver model=fake:fixtures/model-answer.yaml
```

The fake model needs its own script for this feature (`fixtures/model-answer.yaml`: an answer and a judgement per ticket). With a real model, use the `--driver model=skein_drivers_model.openai:OpenAIModel` of the section above instead. A second run is answered by the result cache: nothing is searched or asked again.

## A large file

`features/triage-large.feature` is the same work for a file too big to treat in one step: an outline straight over the CSV, 500 rows per pass, and the parts joined into one file. No step prepares the file: the core indexes it, and each pass reads only its rows.

```console
skein run features/triage-large.feature --input tickets=data/big.csv
```

A run that stops half way is continued with `skein resume <run-id>`: the passes that are done are not run again, and the model is not asked about their rows. (The result cache is on by default and also spares the rows of a rerun.)

## Tests

```console
uv run pytest examples/ticket-triage -q          # on fakes
uv run pytest examples/ticket-triage -m live     # one run on a real model; needs the key and a model name
```
