# Decisions

Decisions made while building. One row per decision.

| Question | Decision | Task |
|---|---|---|
| How do the repositories name each other? | The workspace folder holds `Core/`, `Drivers/` and `Steps/`. Sibling paths, `[tool.uv.sources]` and the CI checkout folders use `../Core`, `../Drivers`, `../Steps`. The GitHub names (`iRavenIO/Skein`, `iRavenIO/skein-drivers`, `iRavenIO/skein-steps`) do not change. | workspace |
| Which core does this repository build on? | The core's version 0.2.1: the language of its docs/20, `@given`/`@when`/`@then`, validation rules, the result cache, and outlines that index list files themselves. Every package depends on `skein>=0.2.1,<1`. | plan 0.2.1 |
| What belongs in a step package? | Only steps that many projects would write the same way. The logic of one problem is a step in that project's `steps/` folder; the example's grounded answer (T6.3) is one, to show it. No package step takes a table of outputs and inputs to solve a whole problem. | plan 0.2.1 |
| Why is there no `index_rows`? | The core indexes a list file for an outline (`PER [row] IN {input.file}`) in a job of its own, and each worker reads its row. A step for it would do the same work a second time. | plan 0.2.1 |
| Why `evaluate` and `retrieve`? | Comparing an output with labelled data and grounding an answer in documents are what most AI pipelines need, and what the HackerRank-style problems ask for. `evaluate` uses no model; `retrieve` uses the `search` driver. | plan 0.2.1 |

## Decisions made during implementation

| Question | Decision | Task |
|---|---|---|
| Two packages both started with the template's `echo` step; `skein docs` refuses two pages named `step-echo.md`. | `scripts/new.py package <name>` names the template step `<name>_echo` (`data_echo`, `ai_echo`), in its module, test, entry point and README. They are deleted with the first real step (T2.1, T3.1). The template itself is unchanged. | T1.1 |
| Which Python and which `skein` version does the workspace use? | Python 3.12 (`.python-version`, as the core); the template asks for `skein>=0.2.1,<1`, as docs/layout.md does. | T1.1 |
| How do the tests of a package use the packages of the workspace? | The root `pytest` options add `--import-mode=importlib` (two packages can have a test file of the same name) and `pythonpath = ["templates/package/src"]` for the template's own test. Steps are loaded by `[use] steps = ["skein-steps-data"]` through their entry points. | T1.1 |
| `make check` runs `mypy` on `examples/ticket-triage/tests`, which does not exist before T4.1. | A skeleton `examples/ticket-triage/skein.toml` (both packages, `files` on `LocalFiles`) and `tests/test_layout.py` exist from T1.1; T4.1 grows them. | T1.1 |
| Where is the new CI workflow? | In `.github/ci.next.yml`, not in `.github/workflows/ci.yml`: the GitHub login used for this work has no `workflow` scope, so a push that changes a workflow file is refused. Move it with `mv .github/ci.next.yml .github/workflows/ci.yml` (it runs `make check`, with the three repositories side by side) from a login that has the scope. | T1.2 |
