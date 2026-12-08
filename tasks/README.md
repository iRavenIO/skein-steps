# Tasks: building the first step packages

Result: `skein-steps-data` 0.1.0 and `skein-steps-ai` 0.1.0, and the `ticket-triage` example running on fakes and, with a key, on OpenAI.

**Before the first task:** the core's Stage 11 and every task of `../skein-drivers/tasks/STATUS.md` must be done. If not, stop and finish them first.

## The stages

| Stage | File | Result |
|---|---|---|
| 1 | [01-setup.md](01-setup.md) | the workspace, two empty packages, `make check`, CI |
| 2 | [02-data.md](02-data.md) | the data steps |
| 3 | [03-ai.md](03-ai.md) | the AI steps |
| 4 | [04-example.md](04-example.md) | the ticket-triage example |
| 5 | [05-finish.md](05-finish.md) | docs in sync, versions 0.1.0, tags |
| 6 | [06-large.md](06-large.md) | the large-source steps and example, versions 0.2.0. Starts only after core Stage 12 and drivers Stage 6. |

Progress is tracked in [STATUS.md](STATUS.md).

## Working rules

The working rules of `../skein-drivers/tasks/README.md` apply here unchanged, with this repository's `docs/` as the specification, plus the core's `docs/04`, `docs/05`, `docs/12` and `docs/17` and the drivers' `docs/`.

A change a driver needs is made in `../skein-drivers`, a change the core needs in `../Skein`: each with its own test, commit and decision row there.

## The task template

```text
### T<stage>.<n> · Title
Read:       the doc sections that specify it
Build:      files, classes, functions
Details:    decisions that the docs leave to the implementation
Tests:      what to test
Done when:  commands that must succeed
```
