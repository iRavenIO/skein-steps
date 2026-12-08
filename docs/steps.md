# The steps

Two packages of steps. Every step is one file, written with the keyword decorator ([core docs/05](https://github.com/iRavenIO/Skein/blob/main/docs/05-steps.md)), and appears in `skein catalog`.

| Package | Import | Drivers it needs | Steps |
|---|---|---|---|
| `skein-steps-data` | `skein_steps_data` | `files` | read, count, list, write |
| `skein-steps-ai` | `skein_steps_ai` | `model`, and `files` for the row step | ask, classify, extract, judge, classify rows |

A project uses them with `[use] steps = ["skein-steps-data", "skein-steps-ai"]` and binds `files` and `model` in `skein.toml`. Steps name the bindings `files` and `model`; a project with other names uses `With files = …` on a line.

All of these steps are **safe**: every capability they declare is read-only or idempotent ([skein-drivers docs](https://github.com/iRavenIO/skein-drivers)). They are retried and re-run on resume. Steps that use `model` are skipped by a dry run and declare `dry_outputs`.

## `skein-steps-data`

| Name | Line | Capabilities | Outputs |
|---|---|---|---|
| `read_rows` | `Then read the rows of {path}` | `files: rows` | `rows: list` |
| `read_document` | `Then read the document {path}` | `files: read` | `document: dict` |
| `count_rows` | `Then count the rows of {path}` | `files: rows` | `count: int` |
| `list_files` | `Then list the files matching {pattern}` | `files: list` | `paths: list` |
| `write_rows` | `Then write {rows:json} to {path}` | `files: write` | `path: str`, `count: int` |

- `read_rows` gives every item of the file. It is for small files: outputs are limited to `max_output_bytes` (1 MiB by default); a larger file fails the line with the core's oversize error. For large files, use a step that streams, such as `classify_rows`.
- `read_document` fails with `Result.fail` when the file is not a mapping (use `read_rows` for lists).
- `count_rows` streams and counts; memory does not grow with the file.
- `write_rows` accepts a list; the format comes from the extension.

## `skein-steps-ai`

| Name | Line | Capabilities | Outputs | Codes |
|---|---|---|---|---|
| `ask` | `Then ask the model {prompt}` | `model: complete` | `answer: str` | |
| `classify` | `Then classify {text} as one of {labels:list}` | `model: structured` | `label: str`, `reason: str` | |
| `extract` | `Then extract {fields:list} from {text}` | `model: structured` | `data: dict` | |
| `judge` | `Then judge {answer} with the rubric` + doc string | `model: structured` | `passed: bool`, `score: float`, `reason: str` | `2: rejected` |
| `classify_rows` | `Then classify each row of {source} by {column} as one of {labels:list} into {target}` | `files: rows, writer`; `model: structured` | `target: str`, `rows: int`, `counts: dict` | |

### Prompts

Each step has its system prompt in a module constant (`SYSTEM`) and builds its user prompt from its parameters. The schemas:

| Step | Schema of the answer |
|---|---|
| `classify` | `{label: string, enum: labels; reason: string}` |
| `extract` | an object with one string property per field, all required |
| `judge` | `{passed: boolean; score: number (0 to 1); reason: string}` |
| `classify_rows` | as `classify`, per row |

To change a prompt, subclass the step in the project and keep the pattern ([core docs/05 · Overriding a package step](https://github.com/iRavenIO/Skein/blob/main/docs/05-steps.md#overriding-a-package-step)). The `SYSTEM` constant is the documented thing to override.

### Behaviour

- `classify`: a label not in `labels` (the provider ignored the enum) fails with `Result.fail("the model answered <x>, not one of <labels>")`.
- `judge`: the rubric is the line's doc string (the `text` parameter); a line without one is a plan problem of the core (a missing parameter). Code `2` when `passed` is false, so a feature can loop: `On rejected go to: Fix, at most 3 times`. `score` outside 0 to 1 is clamped and logged as a warning.
- `classify_rows`:
  - streams `source` with `files.rows`, writes `target` with `files.writer`: each input row as it was, plus `label` and `reason`. The target format follows its extension (`.jsonl` recommended; `.csv` works when every row is a flat mapping).
  - one `structured` call per row. A retryable `DriverError` on one row is tried again for that row, up to `row_attempts` (step field, default 3), before the step fails; a non-retryable one fails the step at once. Because the writer is atomic, a failed step leaves no partial target.
  - a row without `column` fails the step with `Result.fail`, naming the row number.
  - `counts` is label → number of rows.
  - logs one `info` record every 100 rows (`fields.rows`) and one at the end, and a `debug` record per row (`fields.row`, `fields.label`).
- Every AI step adds nothing to metrics itself: the model driver counts calls and tokens.

### Dry run

| Step | `dry_outputs` |
|---|---|
| `ask` | `answer: ""` |
| `classify` | `label: ""`, `reason: ""` |
| `extract` | `data: {}` |
| `judge` | `passed: true`, `score: 1.0`, `reason: ""` |
| `classify_rows` | `target: ""`, `rows: 0`, `counts: {}` |

## The example project: `examples/ticket-triage`

A project that shows the whole path: a CSV of support tickets in, one JSONL of classified tickets out, a judge on the result, and the run log.

```text
examples/ticket-triage/
├── README.md                 # run it on fakes; run it on OpenAI
├── skein.toml                # [use] both packages; files -> LocalFiles; model -> fake by default
├── config/drivers/model.yaml # model: <name>, used with the real binding
├── data/tickets.csv          # 24 invented tickets: id, text
├── fixtures/model.yaml       # scripted answers for the fake
├── features/triage.feature
└── tests/test_triage.py
```

```gherkin
Feature: Triage support tickets

  Scenario: Main
    Then count the rows of data/tickets.csv
    Then classify each row of data/tickets.csv by text as one of bug, billing, question into out/triaged.jsonl
    Then judge {classify_rows.counts} with the rubric
      """
      Pass if no single label has more than two thirds of the tickets.
      """
```

The exact line syntax follows the core's [docs/04](https://github.com/iRavenIO/Skein/blob/main/docs/04-feature-language.md); if a literal above does not parse as written, the feature is adjusted to the language, never the other way.

Running it with OpenAI: `skein run features/triage.feature --driver model=skein_drivers_model.openai:OpenAIModel` with `SKEIN_DRIVERS__MODEL__API_KEY` set. The run log is in `logs/triage/<run-id>.jsonl`.
