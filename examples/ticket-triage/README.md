# ticket-triage

A Skein project that reads support tickets from a CSV, asks a model to label each one, compares the labels with the right ones, and has a judge look at the result. It uses `skein-steps-data` and `skein-steps-ai`.

| Path | What |
|---|---|
| `data/tickets.csv`, `data/labels.csv` | 24 invented tickets (`id`, `text`) and their right labels |
| `fixtures/model.yaml` | the answers of the fake model (two are wrong on purpose) |
| `flows/triage.skein` | all rows in one step: count, classify, compare, judge |
| `flows/triage-each.skein` | one ticket per pass, for projects where each ticket takes several steps |
| `flows/triage-small.skein` | the first six tickets, for a cheap run on a real model |
| `flows/triage-v040.skein`, `data/tickets-v040.csv`, `data/help/` | the whole path for ten tickets: screen, classify, answer, judge, escalate |
| `flows/triage-similar.skein` | the past tickets most like each new one |
| `flows/answer.skein`, `docs/`, `steps/answer.py` | grounded answers: tickets answered from six help pages |
| `config/drivers/model.yaml` | the settings of the real model (commented out) |

## Run it

It needs no key: the model is a fake. The two runs take about a minute.

```console
uv sync --all-extras                 # in the repository that holds this folder
cd examples/ticket-triage
skein run flows/triage.skein
skein run flows/triage-each.skein --input tickets=data/tickets.csv
```

`evaluate` finds the two wrong labels: accuracy 22/24 for `label`, and a report with tickets 5 and 17.

## Run it on OpenAI

1. In `config/drivers/model.yaml` remove the `#` and replace the placeholder with a model name you may use.
2. Put the key in the environment (it is a secret and is read from nowhere else):

```console
export SKEIN_DRIVERS__MODEL__API_KEY=...
skein config model                   # shows every setting and where it came from
skein run flows/triage-small.skein --driver model=skein_drivers_model.openai:OpenAIModel
```

Start with `triage-small.skein`: six tickets, seven calls. `skein run … --dry-run` plans the run and skips every step that calls a model.

## Where things are

- The files a run writes are in `.runs/<run-id>/steps/`; `skein runs` lists the runs and their ids.
- The run log is `logs/triage/<run-id>.jsonl`: one line per event, with the records of the drivers (at `debug`: `SKEIN_SERVICES__LOG__LEVEL=debug`).
- A run that stopped can be continued: `skein resume <run-id>`.

## Grounded answers

`flows/answer.skein` answers tickets from the help pages in `docs/`. It indexes the pages once (`GIVEN the documents`), and for each ticket finds the three best passages (`retrieve`), has a model write the answer from them with the step of this project (`steps/answer.py`: what a good answer is belongs here, not in a package), and judges it. `SAMPLE 6` keeps a trial run short and cheap: the same six tickets every time.

```console
skein run flows/answer.skein --input tickets=data/tickets.csv \
  --driver model=fake:fixtures/model-answer.yaml
```

The fake model needs its own script for this flow (`fixtures/model-answer.yaml`: an answer and a judgement per ticket). With a real model, use the `--driver model=skein_drivers_model.openai:OpenAIModel` of the section above instead. A second run is answered by the result cache: nothing is searched or asked again.

## Every ticket to an answer

`flows/triage-v040.skein` takes ten tickets of two companies from text to an answer, and shows what version 0.4 and later of Skein added. It runs without a key: `fixtures/rule_model.py` answers from a few words.

```console
skein run flows/triage-v040.skein --input tickets=data/tickets-v040.csv
skein export last out/                # out/rows.jsonl and out/report.md
```

| Line of the flow | What it shows |
|---|---|
| `WITH the fast model [model_fast]`, `WITH the careful model [model_smart]` | Two bindings of one driver. In `skein.toml`, `model_smart` has `extends = "model_fast"`; its file in `config/drivers/` holds only the name of the model. |
| `WHEN {ticket.Issue} is screened for instructions` | Rules look for orders to the model. `ON the text gives orders [flagged]` sends the ticket to `Injection`, so no model reads it. The rules find some attempts, not all. |
| `WHEN pick {ticket.Company}` | A route on a field of a row: `ON the company is not known [company = unknown]`. |
| `{ticket.Subject} / {ticket.Issue}` | A template of two fields of a row. |
| `as one of {config.ticket_labels} at 0.7` | Labels with descriptions from `skein.toml`, and the confidence the line asks for. `ON the model is not [!sure]` sends the rest to a person. |
| `ON the classification has [failed]` with `GO to a person [Escalate]` | A classification that fails gives a safe row, and the pass passes. |
| `under data/help/{ticket.Company}/` | Only the help pages of the ticket's company are searched. |
| `is judged against {passages.file}` | Every fact of the answer must be in the passages. `ON the judge [rejected] the answer` and `ON the judgement has [failed]` send the ticket to a person, also when no page was found. |
| `IN PARALLEL {4}`, `ALLOW {10%} FAILURES` | Four tickets at a time. One failed ticket of ten is allowed: the run passes with exit status 5, and the ticket is missing from the rows. |
| `RETURN {rows.file} AS [rows] AND {report.file} AS [report]` | Two named results, which `skein export` copies. |

`steps/record_ticket.py` and `steps/report_tickets.py` share the teams in `steps/_areas.py`. When the project binds a driver named `decide`, the classification asks it in place of `model_fast`.

## A large file

`flows/triage-large.skein` is the same work for a file too big to treat in one step: an outline straight over the CSV, 500 rows per pass, and the parts joined into one file. No step prepares the file: the core indexes it, and each pass reads only its rows.

```console
skein run flows/triage-large.skein --input tickets=data/big.csv
```

It needs a real model and `data/big.csv`, which is not in the repository: [flows/](flows/README.md#how-to-use-it) shows how to make one.

A run that stops half way is continued with `skein resume <run-id>`: the passes that are done are not run again, and the model is not asked about their rows. (The result cache is on by default and also spares the rows of a rerun.)

## Not finished

Not run on a real model here. [tests/](tests/README.md) has a test for it, which needs a key and the name of a model.
