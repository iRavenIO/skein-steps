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
| Can `write_rows` (and every step that makes a file) give `dry_outputs`? `L014` asks for a typed value, and a `File` could not be one. | A change in the core, with its own test: **iRavenIO/Skein#10**, `File("name")` in `dry_outputs` is the file the step would have made, and a dry run commits a reference to it without creating it. `write_rows` has `dry_outputs={"file": File("dry-run"), "count": 0}`. Until #10 is merged the steps are built against a local checkout of the core with #9 and #10. | T2.2 |
| Which capabilities does `write_rows` call? | `write` for a plain list; `rows` and `writer` when the list holds files (docs/steps.md said `write` only). | T2.2 |
| What does `write_rows` do with `None` items? | It skips them, and logs a warning, only when the list holds at least one file (the `results` of an outline whose passes return files, where `None` is a failed pass). In a list without files a `None` is data and the driver decides. A list that mixes files and other items fails. | T2.2 |
| What is a valid `name`? | A file name: no folder, not empty, not `.` or `..`. A path fails the line (`Result.fail`) and nothing is written. An extension that no format knows is text: rows that are not lines fail without retry. | T2.2 |
| Where is the check that every example matches exactly one step? | `tests/test_examples.py` at the root, for both packages together (a pattern of one package can clash with one of the other). | T2.2 |
| How does `evaluate` match and compare rows? | The key and every value are compared as text, trimmed and lower case (`None` is empty), so `"Billing "` equals `billing` and the number `2` equals `"2"`. A row of `output` that `expected` does not know is ignored; a key of `expected` that `output` lacks is `missing` and goes in the report. A column that only one of the files has is not compared; `accuracy` for a column counts the matched rows that have it in both. | T2.3 |
| What if no row matches? | `accuracy` is `{}`, `rows` is 0, and every key of `expected` is missing. | T2.3 |
| What does `evaluate` write, and when? | `evaluation.jsonl` through `files.writer`, so a failed step (a repeated key, a row without the key) leaves no file. The missing keys are written after the differences, in the order of `expected`. | T2.3 |
| How is the catalog checked? | `tests/catalog.md` of the data package is the output of `skein catalog --format md` in a project that uses the package; a test compares it. When a step changes, the test says "update tests/catalog.md"; regenerate it with the command in the test. | T2.3 |
