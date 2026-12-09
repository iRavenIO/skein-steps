# Decisions

Decisions made while building. One row per decision.

| Question | Decision | Task |
|---|---|---|
| How do the repositories name each other? | The workspace folder holds `Core/`, `Drivers/` and `Steps/`. Sibling paths, `[tool.uv.sources]` and the CI checkout folders use `../Core`, `../Drivers`, `../Steps`. The GitHub names (`iRavenIO/Skein`, `iRavenIO/skein-drivers`, `iRavenIO/skein-steps`) do not change. | workspace |
| Which core does this repository build on? | The core's version 0.2.1: the language of its docs/20, `@given`/`@when`/`@then`, validation rules, the result cache, and outlines that index list files themselves. Every package depends on `skein>=0.2.1,<1`. | plan 0.2.1 |
| What belongs in a step package? | Only steps that many projects would write the same way. The logic of one problem is a step in that project's `steps/` folder; the example's grounded answer (T6.3) is one, to show it. No package step takes a table of outputs and inputs to solve a whole problem. | plan 0.2.1 |
| Why is there no `index_rows`? | The core indexes a list file for an outline (`PER [row] IN {input.file}`) in a job of its own, and each worker reads its row. A step for it would do the same work a second time. | plan 0.2.1 |
| Why `evaluate` and `retrieve`? | Comparing an output with labelled data and grounding an answer in documents are what most AI pipelines need, and what the HackerRank-style problems ask for. `evaluate` uses no model; `retrieve` uses the `search` driver. | plan 0.2.1 |
