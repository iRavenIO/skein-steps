# review-merged

A Skein project that runs on a schedule. Every five minutes it asks GitLab what was merged since the last round, lets a model review each change, and writes the review as a comment. Nothing listens and no server is needed.

| Path | What |
|---|---|
| [flows/](flows/README.md) | the flow |
| [steps/](steps/README.md) | the step that reviews a change, and the one for a change that the model refuses |
| [fixtures/](fixtures/README.md) | the answers of the fake GitLab and the fake model |
| [tests/](tests/README.md) | the tests of the example |

It uses `skein-steps-gitlab`.

## Run it

It needs no key and reaches nobody: GitLab and the model are fakes.

```console
uv sync --all-extras                 # in the repository that holds this folder
cd examples/review-merged
skein run flows/review-merged.skein  # one round: two merge requests are reviewed
skein run flows/review-merged.skein  # the next round: both were done, so nothing is written
skein once list                      # what was done
```

A run by hand works at any time. `START every 5 minutes` starts nothing by itself: it says how often the flow is meant to run.

## Put it on a schedule

A trigger writer makes the file for a system that has a clock. This prints the text for cron:

```console
python -c "from skein import Skein; print(*Skein('.').triggers(['crontab']).values())"
```

```text
CRON_TZ=UTC
*/5 * * * * cd /path/to/review-merged && skein run flows/review-merged.skein
```

It only prints. Put the line into your crontab yourself. The names `gitlab-ci` and `github-actions` work in the same way, with the writers of [skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/gitlab.md). There the disk is gone after each run, so set a run store that stays, such as one on S3: `{last.started}` and `ONCE` live in it.

## How nothing is missed or done twice

| Part of the flow | What it does |
|---|---|
| `merged since {last.started}` | The window begins where the last good round started. If the machine was off, the next round takes the longer time. Until one round has passed, each looks back five minutes only. |
| `ONCE for the merge request {mr.id}` under `Review` | Two windows overlap a little. A merge request that was reviewed is skipped, and the model is not asked again. |
| `ONCE for the merge request {mr.id}` under the comment | If the answer of GitLab is lost, nobody knows whether the comment is there. The line then stops instead of writing a second one. |
| `OTHERWISE the comment says that the model refused` | A model that refuses a change would refuse it in every round. So the comment asks a person to look, and the merge request is done. After any other failure this step fails too, and the review stays failed. |
| `ALLOW {0} FAILURES` | One failed review fails the round, after the others are done. So `{last.started}` does not move, and the next round tries it again. |

**When every round fails,** look at the merge request that fails: `skein show last`. If its comment was lost, look in GitLab. If it is not there, free it with `skein once forget`. Meanwhile the others are still reviewed.

## Use the real services

Replace the tables in `skein.toml`. The flow does not change.

```toml
[drivers.gitlab]
use = "skein_drivers_gitlab:GitLabApi"

[drivers.model]
use = "skein_drivers_model.openai:OpenAIModel"
```

- The keys come from the environment: `SKEIN_DRIVERS__GITLAB__TOKEN` and `SKEIN_DRIVERS__MODEL__API_KEY`. The name of the model is in `config/drivers/model.yaml`.
- Set `project` in `[config]`.
- Start with `--dry-run`. It reads from GitLab, asks no model and writes nothing.
- The changes go to the service of the model. Check that you may send your code there.
- A change is a text from outside. The model may be tricked by what stands in it, so its review does not replace that of a person.

## Limits

Tested with fakes only: not with a real GitLab, a real model or a real cron.
