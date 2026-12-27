# support-desk

A Skein project that answers support tickets by email. A model labels each ticket and writes an answer from the help pages, and a second question checks the answer. A ticket that the model is not sure about, or whose answer is not in the help pages, becomes an issue in GitLab for a person. At the end a message in Slack says how it went.

No customer gets the same answer twice, however often the flow runs.

| Path | What |
|---|---|
| [flows/](flows/README.md) | the flow |
| [steps/](steps/README.md) | the two steps that only this project needs |
| [data/](data/README.md) | ten invented tickets and three help pages |
| [fixtures/](fixtures/README.md) | the stand-ins for the model and the mail server |
| [config/](config/README.md) | the names of the models |
| [tests/](tests/README.md) | the tests of the example |

It uses `skein-steps-data`, `-ai`, `-email`, `-gitlab` and `-slack`.

## Run it

It needs no key and reaches nobody: every service is a stand-in.

```console
uv sync --all-extras                 # in the repository that holds this folder
cd examples/support-desk
skein run flows/answer-tickets.skein --input tickets=data/tickets.csv
```

Eight tickets get a mail, two an issue. Run it again, and the lines `mail` and `issue` do not run: `skein show` says `once` there. `skein once list` shows their records.

```console
skein run flows/answer-tickets.skein --input tickets=data/tickets.csv --dry-run    # sends nothing
skein plan flows/answer-tickets.skein --input tickets=data/tickets.csv             # where each line runs
```

## What the flow shows

| Line of the flow | What it does |
|---|---|
| `WITH the fast model [model_fast]` | One of two models with the same driver. `skein.toml` says what the name means. |
| `ON the model is not [!sure]` | A ticket whose label is less sure than 0.7 goes to a person. |
| `REQUIRES a place of its own [container]` | The line runs on an executor that offers `container`. Here that is a second `local` one. |
| `ON the judge [rejected] the answer` | An answer with a fact that no help page has is not sent. |
| `ONCE for the ticket {ticket.id}` | One mail and one issue per ticket, over all runs. |
| `NEEDS {item} because {reason}` | What the scenario `Escalate` takes. It can read nothing else of the flow. |
| `ALLOW {10%} FAILURES` | One failed ticket of ten is allowed. The run then ends with exit status 5. |
| `ONCE in this run` | The summary has no value, so each run posts its own, but never twice in one run. |
| `OTHERWISE the line is skipped` | When Slack does not take the summary, the tickets are done all the same. The run passes, and a warning at its end says that a failure was settled. |
| `ON the run has [failed]` | A run that fails posts a message to another channel. |

**When the mail server breaks off,** nobody knows whether the mail went out. The ticket fails with the reason `interrupted`, and later runs do not send it either. Look in the mailbox. If it was not sent, free it with `skein once forget`.

**Keep the ids of the tickets.** `ONCE` knows a ticket by its `id`, so two tickets must never have the same one.

## Use the real services

Replace the tables in `skein.toml`. The flow does not change.

| Binding | `use` | Secret, from the environment | Settings |
|---|---|---|---|
| `model` | `skein_drivers_model.openai:OpenAIModel` | `SKEIN_DRIVERS__MODEL__API_KEY` | the model names in `config/drivers/` |
| `email` | `skein_drivers_email:SmtpEmail` | `SKEIN_DRIVERS__EMAIL__PASSWORD` | `config/drivers/email.yaml` ([docs](https://github.com/iRavenIO/skein-drivers/blob/main/docs/email.md)) |
| `gitlab` | `skein_drivers_gitlab:GitLabApi` | `SKEIN_DRIVERS__GITLAB__TOKEN` | `config/drivers/gitlab.yaml` ([docs](https://github.com/iRavenIO/skein-drivers/blob/main/docs/gitlab.md)) |
| `slack` | `skein_drivers_slack:SlackApi` | `SKEIN_DRIVERS__SLACK__TOKEN` | none ([docs](https://github.com/iRavenIO/skein-drivers/blob/main/docs/slack.md)) |

- Remove the line `contract` of `email`.
- Set `channel`, `alerts` and `project` in `[config]`.
- Start with a dry run, then with one ticket whose address is your own.
- A ticket is a text from outside. The check against the help pages stops most answers that a ticket could trick the model into, not all.

## Limits

Tested with fakes only: not with a real model, mail server, GitLab or Slack, nor in a real container.
