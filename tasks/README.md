# Tasks: building the first step packages

Result: `skein-steps-data` 0.1.0 and `skein-steps-ai` 0.1.0, and the `ticket-triage` example running on fakes and, with a key, on OpenAI, on the core's version 0.2.1.

**Before the first task:** the core's Stages 11 to 13 (version 0.2.1) and every task of `../Drivers/tasks/STATUS.md` (with the `search` driver) must be done. If not, stop and finish them first.

Feature files use the core's language of 0.2.1 ([core docs/20](https://github.com/iRavenIO/Skein/blob/main/docs/20-language-0.2.1.md)). Steps use `@given`, `@when` and `@then` as [docs/steps.md · Rules for every step here](../docs/steps.md#rules-for-every-step-here) says, declare validation rules where a shape is fixed, and `cache=True` when they call `model` or `search`.

## The stages

| Stage | File | Result |
|---|---|---|
| 1 | [01-setup.md](01-setup.md) | the workspace, two empty packages, `make check`, CI |
| 2 | [02-data.md](02-data.md) | the data steps |
| 3 | [03-ai.md](03-ai.md) | the AI steps |
| 4 | [04-example.md](04-example.md) | the ticket-triage example |
| 5 | [05-large.md](05-large.md) | the large-source steps and the large example |
| 6 | [06-search.md](06-search.md) | indexing documents and retrieving passages, and a grounded answer in the example |
| 7 | [07-finish.md](07-finish.md) | docs in sync, versions 0.1.0 |
| 8 | [08-media.md](08-media.md) | describe, label and read an image; transcribe audio |
| 9 | [09-speak.md](09-speak.md) | text to speech, `skein-steps-ai` 0.2.0 |

Progress is tracked in [STATUS.md](STATUS.md).

## Working rules

The working rules of `../Drivers/tasks/README.md` apply here unchanged, with this repository's `docs/` as the specification, plus the core's `docs/04`, `docs/05`, `docs/12`, `docs/17` and `docs/20` and the drivers' `docs/`.

A change a driver needs is made in `../Drivers`, a change the core needs in `../Core`: each with its own test, commit and decision row there.

## The task template

```text
### T<stage>.<n> · Title
Read:       the doc sections that specify it
Build:      files, classes, functions
Details:    decisions that the docs leave to the implementation
Tests:      what to test
Done when:  commands that must succeed
```
