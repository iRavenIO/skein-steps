# `examples`

Skein projects that use the step packages of this repository. A project is a folder with a `skein.toml`, flow files and, when it needs them, its own steps. The examples are not packages and are never published.

## Contents

| Folder | What it shows |
|---|---|
| [ticket-triage/](ticket-triage/README.md) | Label support tickets, answer them from help pages, search similar ones, work through a large file |
| [support-desk/](support-desk/README.md) | Answer support tickets by email, open an issue for the rest, and do neither twice |
| [review-merged/](review-merged/README.md) | Every five minutes, review what was merged in GitLab, each merge request once |
| [forecast/](forecast/README.md) | Forecast the next days of a series of sales, with a fake driver and with a model that runs beside the flow |

## How to use it

All run without a key, on fake drivers. From the repository root:

```console
uv sync --all-extras
cd examples/ticket-triage
uv run skein run flows/triage.skein
```

A run writes its files to `.runs/` and its log to `logs/` in the project folder. Git ignores both.

## Dependencies

- The step packages that each `skein.toml` lists under `[use]` ([packages/](../packages/README.md)), the core and the drivers.
- Nothing depends on the examples.

## Rules here

- An example runs on fakes, so it costs nothing and needs no key.
- Logic of one problem is a step in the example's own `steps/` folder, not in a package ([docs/steps.md](../docs/steps.md#what-belongs-in-a-package)).

## Test

```console
uv run pytest examples -q
```

The ticket-triage tests include a run over 20,000 rows, so they take longer than the tests of a package.

## Not finished

Only ticket-triage has a test with a real service. The other examples were run on stand-ins only. The live test of ticket-triage has not been run here.
