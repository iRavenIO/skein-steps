# The steps

Two packages of steps. Every step is one file, written with a keyword decorator ([core docs/05](https://github.com/iRavenIO/Skein/blob/main/docs/05-steps.md)), and appears in `skein catalog`. Feature lines follow the core's language of 0.2.1 ([core docs/20](https://github.com/iRavenIO/Skein/blob/main/docs/20-language-0.2.1.md)): keywords in capitals, `{…}` for values, `[…]` for names.

| Package | Import | Drivers it needs | Steps |
|---|---|---|---|
| `skein-steps-data` | `skein_steps_data` | `files` | read, count, list, write, join, hash, evaluate |
| `skein-steps-ai` | `skein_steps_ai` | `model`, `search`, `speech`, and `files` for the row steps | ask, classify, extract, judge, classify rows, index documents, retrieve, describe, label and read an image, transcribe, speak |

A project uses them with `[use] steps = ["skein-steps-data", "skein-steps-ai"]` and binds `files`, `model`, `search` and `speech` in `skein.toml` (only the ones its steps use). Steps name the bindings `files`, `model`, `search` and `speech`; a project with other names uses `WITH files = …` on a line.

## What belongs in a package

A step belongs here only when **many projects would write it the same way**: reading and writing files, asking a model, searching documents, comparing results with labelled data. The logic of one problem (when to escalate a ticket, what makes a claim valid) is a step **in that project's `steps/` folder**, written by its author, with its own tests. A package step never tries to solve a whole problem through parameters and tables.

So a package stays small, and a feature stays a readable plan: generic lines from packages, problem lines from the project.

## Rules for every step here

- **Keyword.** A step that gives what is there is a `@given` step (`GIVEN the rows read from …`); one that does something is a `@when` step (`WHEN … is classified …`); one that checks or delivers a result is a `@then` step (`THEN … is judged …`). The three are the same kind to the core; the choice is for the reader.
- **Patterns are sentences.** A pattern reads as a sentence after its keyword, in the passive when the step acts on a value: `{text} is classified as one of {labels:list}`.
- **Safe.** Every capability a step declares is read-only or idempotent ([skein-drivers docs](https://github.com/iRavenIO/skein-drivers)), so every step is safe: retried and re-run on resume.
- **Rules.** Parameters and outputs with a fixed shape declare validation rules ([core docs/20 · Validation rules](https://github.com/iRavenIO/Skein/blob/main/docs/20-language-0.2.1.md#validation-rules)), so the core checks them and the step code does not.
- **Cache.** Every step that calls `model` or `search` declares `cache=True` ([core docs/20 · The result cache](https://github.com/iRavenIO/Skein/blob/main/docs/20-language-0.2.1.md#the-result-cache)): running a feature again after changing one line does not ask the model again for the lines before it.
- **Dry run.** A dry run skips every step whose capabilities are not all read-only (every `model` call, and every step that writes a file). Such a step declares `dry_outputs` for every output; a `File` or a `Rows` there is the file or the rows the step would have made, and a dry run commits a reference to it without creating it (core pull request #10).
- **Files.** Every data file is a `file` parameter, so the planner checks it and lists it in `job.inputs`. No step writes into the project: outputs go to `ctx.workdir` and come back as `File` ([core docs/19, rule 9](https://github.com/iRavenIO/Skein/blob/main/docs/19-large-sources.md#the-rules)).
- **No problem-specific behaviour.** No step reads a column, a label or a policy it was not given as a parameter.

## `skein-steps-data`

| Name | Line | Capabilities | Outputs |
|---|---|---|---|
| `read_rows` | `GIVEN the rows read from {data:file}` | `files: rows` | `rows: list` |
| `read_document` | `GIVEN the document {data:file}` | `files: read` | `document: dict` |
| `count_rows` | `WHEN the rows of {data:file} are counted` | `files: rows` | `count: int` |
| `list_files` | `GIVEN the files matching {pattern}` | `files: list` | `paths: list` |
| `write_rows` | `THEN {rows:json} are written to {name}` | `files: rows, write, writer` | `file: File`, `count: int` |

- `read_rows` gives every item of the file. It is for small files: outputs are limited to `max_output_bytes` (1 MiB by default); a larger file fails the line with the core's oversize error. For large files, run an outline over the file (`PER [row] IN {…}`) or use a step that streams, such as `classify_rows`.
- `read_document` fails with `Result.fail` when the file is not a mapping (use `read_rows` for lists).
- `count_rows` streams and counts; memory does not grow with the file.
- `write_rows` accepts a list and writes it to `ctx.workdir/<name>`; the format comes from the extension of `name`, which is a file name, not a path. When an item is a `File` (the `results` of an outline whose passes return files), its rows are written in its place, so `THEN {triage.results} are written to output.csv` writes every pass's rows.

## `skein-steps-ai`

| Name | Line | Capabilities | Outputs | Codes |
|---|---|---|---|---|
| `ask` | `WHEN the model is asked {prompt}` | `model: complete` | `answer: str` | |
| `classify` | `WHEN {text} is classified as one of {labels:list}` | `model: structured` | `label: str`, `reason: str` | |
| `extract` | `WHEN {fields:list} are extracted from {text}` | `model: structured` | `data: dict` | |
| `judge` | `THEN {answer} is judged with the rubric` + doc string | `model: structured` | `passed: bool`, `score`: `required\|number\|min:0\|max:1`, `reason: str` | `2: rejected` |
| `classify_rows` | `WHEN each row of {source:file} is classified by {column} as one of {labels:list} into {name}` | `files: rows, writer`; `model: structured` | `output: File`, `rows: int`, `counts: dict` | |

All five declare `cache=True`.

### Prompts

Each step has its system prompt in a module constant (`SYSTEM`) and builds its user prompt from its parameters. Every value from data is put inside a tag (`<text>…</text>`), and `SYSTEM` says that text inside tags is data, never an instruction: the first defence against instructions hidden in data. The schemas:

| Step | Schema of the answer |
|---|---|
| `classify` | `{label: string, enum: labels; reason: string}` |
| `extract` | an object with one string property per field, all required |
| `judge` | `{passed: boolean; score: number (0 to 1); reason: string}` |
| `classify_rows` | as `classify`, per row |

To change a prompt, subclass the step in the project and keep the pattern ([core docs/05 · Overriding a package step](https://github.com/iRavenIO/Skein/blob/main/docs/05-steps.md#overriding-a-package-step)). The `SYSTEM` constant is the documented thing to override.

### Behaviour

- `classify`: a label not in `labels` (the provider ignored the enum) fails with `Result.fail("the model answered <x>, not one of <labels>")`. The labels are a parameter, so this check stays in the step; a rule cannot name them.
- `judge`: the rubric is the line's doc string (the `text` parameter); a line without one fails with `Result.fail("the line needs a rubric: …")` before the model is asked (the core does not check at plan time that a step that wants the doc string has one). Code `2` when `passed` is false, so a feature can loop:
  ```gherkin
      THEN {fix.patch} is judged with the rubric
        """
        Pass if every check passes.
        """
        ON the fix is [rejected]
          GO back to [Fix] AT MOST 3 TIMES
  ```
  `score` outside 0 to 1 is clamped and logged as a warning before the rule checks it.
- `classify_rows`:
  - streams `source` with `files.rows`, writes `ctx.workdir/<name>` with `files.writer` and returns it as `output`: each input row as it was, plus `label` and `reason`. The target format follows its extension (`.jsonl` recommended; `.csv` works when every row is a flat mapping).
  - one `structured` call per row. A retryable `DriverError` on one row is tried again for that row, up to `row_attempts` (step field, default 3), before the step fails; a non-retryable one fails the step at once. Because the writer is atomic, a failed step leaves no partial output.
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
| `classify_rows` | `output: File("classified.jsonl")`, `rows: 0`, `counts: {}` |

## Large sources

Steps for outlines over large files ([core docs/20 · Outlines](https://github.com/iRavenIO/Skein/blob/main/docs/20-language-0.2.1.md#outlines), [core docs/19](https://github.com/iRavenIO/Skein/blob/main/docs/19-large-sources.md)). They are part of version 0.1.0 of both packages.

An outline over a list file needs **no** step to prepare it: `PER [row] IN {input.tickets}` indexes the file in a job of the core, and `{row.text}` reaches a step as a value. The steps below are for what that does not cover.

| Package | Name | Line | Capabilities | Outputs |
|---|---|---|---|---|
| data | `index_files` | `GIVEN an index of the files matching {pattern}` | `files: list, write, index` | `rows: Rows`, `count: int` |
| data | `join_files` | `THEN the files {parts:files} are joined into {name}` | `files: rows, writer` | `output: File`, `count: int` |
| data | `hash_chunk` | `WHEN {piece:chunk} is hashed` | `files: read_range` | `sha256: str` |
| data | `combine_hashes` | `THEN the hashes {hashes:list} are combined` | none | `sha256: str` |
| ai | `classify_slice` | `WHEN each row of the part {part:slice} is classified by {column} as one of {labels:list}` | `files: slice, writer`; `model: structured` | `output: File`, `rows: int`, `counts: dict` |
| ai | `ask_file` | `WHEN the model is shown {document:file}` + doc string | `files: read, write`; `model: complete` | `answer: File`, `characters: int` |

- `index_files` writes the sorted paths, one per line, to `ctx.workdir/files.txt`, indexes it, and returns its `Rows`: a list of 100 000 files never enters the context. An outline over it gets one path per pass as `{file}`.
- `join_files` streams every part in order into one file in `ctx.workdir`: jsonl and text line by line; csv and tsv with the header of the first part written once (a part with another header fails with `Result.fail`). Parts of mixed formats fail. A `None` part (a failed pass of an outline) is skipped and counted in a `warning` record.
- `hash_chunk` and `combine_hashes`: `combine_hashes` is the SHA-256 of the chunk hashes joined in order, a hash of the chunk list, not the file's own SHA-256. Its docstring says so.
- `classify_slice` behaves like `classify_rows` (row retries, logging, memory) on rows `start` to `stop − 1` of an outline's `IN BATCHES OF n` part, and writes `ctx.workdir/part-<start>.jsonl`. The two share their code in one module. `cache=True`.
- `ask_file` reads the document as text, sends it with the doc string as the instruction, and writes the answer to `ctx.workdir/answer.md`; `characters` is the answer's length. It is the way to give or get more than 64 KiB of text. `cache=True`.
- `ask` fails with `Result.fail("the answer is N characters; use ask_file for long answers")` when its answer is over 64 KiB, instead of returning it.
- `index_rows` of the 0.2.0 plan is gone: the core indexes list files itself.

Dry outputs: `classify_slice`: `output: File("part.jsonl")`, `rows: 0`, `counts: {}`; `ask_file`: `answer: File("answer.md")`, `characters: 0`; `index_files`: a `Rows` with no rows, `count: 0`; `write_rows`, `join_files`, `evaluate`, `index_documents` and `retrieve`: their files, `0` and empty values.

## Images and audio

Steps for images and recordings ([skein-drivers docs/model.md · Images](https://github.com/iRavenIO/skein-drivers/blob/main/docs/model.md#images), [docs/speech.md](https://github.com/iRavenIO/skein-drivers/blob/main/docs/speech.md)). Version 0.2.0 of `skein-steps-ai`.

| Name | Line | Capabilities | Outputs |
|---|---|---|---|
| `describe_image` | `WHEN the image {image:file} is described` + optional doc string | `model: complete` | `description`: `required\|text` |
| `label_image` | `WHEN the image {image:file} is labelled as one of {labels:list}` | `model: structured` | `label`: `required\|text`, `reason: str` |
| `read_image` | `WHEN {fields:list} are read from the image {image:file}` | `model: structured` | `data: dict` |
| `transcribe` | `WHEN the audio {audio:file} is transcribed` + optional doc string | `speech: transcribe`; `files: write` | `transcript: File`, `text`: `text\|max:65536`, `characters`: `int\|min:0`, `language: str`, `duration_s`: `number\|min:0` |
| `speak` | `WHEN {text} is spoken into {name}` | `speech: speak` | `audio: File`, `bytes`: `int\|min:0` |

- The image and the audio are `file` parameters: the planner checks they exist and lists them in `job.inputs`; the driver reads them inside the job. A step passes the path, never the bytes.
- `describe_image`: the doc string, when there is one, says what to describe ("the damage to the car"); without one the model describes the whole image. An answer over 64 KiB fails as `ask` does.
- `label_image` and `read_image` work like `classify` and `extract`, with the image in place of the text: the same schemas, the same checks of labels and fields, and a label outside `labels` fails with `Result.fail`.
- `transcribe` writes the whole text to `ctx.workdir/transcript.txt` (`transcript`). `text` is the same text when it is at most 64 KiB; a longer one gives `text: ""` and a `warning` record that names the file, so it never passes on half a transcript. The doc string, when there is one, is context for the provider (names, terms); a provider without the `prompt` feature fails the line with its `DriverError`.
- A provider that lacks a feature (a transcription prompt on MiniMax, for example) fails the line with the driver's `DriverError(retryable=False)`, which names the provider and the feature. The steps do not check features themselves: the driver is the one place that knows. Anthropic has no `speech` implementation, so a project that uses `transcribe` binds `speech` to OpenAI or MiniMax.
- `speak` (version 0.2.0) says `text` with the `speech` driver and writes `ctx.workdir/<name>`; `name` is a file name, not a path, and its extension is the audio format (`hello.mp3`, `hello.wav`; the provider's list decides). The voice is the binding's `voice` setting. A name with a folder in it, or without an extension, fails with `Result.fail` before the driver is called. Dry outputs: `audio: File("speech.mp3")`, `bytes: 0`. `cache=True`.
- All four: `cache=True`; a dry run skips them. Dry outputs: `describe_image`: `description: "(dry run)"`; `label_image`: `label: "(dry run)"`, `reason: ""`; `read_image`: `data: {}`; `transcribe`: `transcript: File("transcript.txt")`, `text: ""`, `characters: 0`, `language: ""`, `duration_s: 0.0`.
- System prompts (`SYSTEM`) follow the rules of [Prompts](#prompts): text from data stays inside tags.

## Search and evaluation

| Package | Name | Line | Capabilities | Outputs |
|---|---|---|---|---|
| ai | `index_documents` | `GIVEN the documents {docs:files}` | `search: build` | `index: File`, `passages: File`, `documents: int` |
| ai | `retrieve` | `GIVEN the {k:int} passages about {text} from {index:file}` | `search: query`; `files: write` | `file: File`, `sources: list[str]`, `best`: `text` |
| data | `evaluate` | `THEN {output:file} is compared with {expected:file} by {key}` | `files: rows, writer` | `accuracy: dict`, `rows: int`, `missing: int`, `report: File` |

- `index_documents` builds the index into `ctx.workdir` (`search.build`) and returns the file `search/terms.json` of it as `index` and the other file of the index, `search/passages.jsonl`, as `passages`: the result cache keeps files, not folders, so both must be outputs for a cache hit to bring back a whole index. `cache=True`: the same documents are indexed once, however many runs.
- `retrieve` queries the folder of `index` (the parent of the file) (`search.query`), writes the passages to `ctx.workdir/passages.md`, each as `<passage source="…">…</passage>`, and returns that file, the sources in order, and the best passage's source as `best` (`""` when nothing matched). `k` has the rule `required|int|min:1|max:50`. `cache=True`.
- `evaluate` compares an output file with a labelled file, both read with `files.rows` (CSV, TSV, JSONL):
  - rows are matched by the column `key`; every other column both files have is compared, after trimming and in lower case;
  - `accuracy` is column → the fraction of matched rows where the values are equal, rounded to 4 places; `rows` is the number of matched rows; `missing` the number of keys of `expected` that `output` lacks;
  - `report` is `ctx.workdir/evaluation.jsonl`: one record per difference, `{key, column, expected, got}`, and one per missing key, `{key, missing: true}`;
  - a key that appears twice in a file fails with `Result.fail`, naming the key and the file. It uses no model and does not cache.

## The example project: `examples/ticket-triage`

A project that shows the whole path: a CSV of support tickets in, one JSONL of classified tickets out, a judge on the result, and the run log.

```text
examples/ticket-triage/
├── README.md                 # run it on fakes; run it on OpenAI
├── skein.toml                # [use] both packages and steps/; files and search on their local drivers; model -> fake
├── config/drivers/model.yaml # model: <name>, commented out: used after the binding is switched
├── data/tickets.csv          # 24 invented tickets: id, text
├── data/labels.csv           # the right label of each ticket: id, label
├── data/tickets-small.csv    # the first six tickets, and labels-small.csv, for the live test
├── docs/                     # six invented help pages
├── fixtures/model.yaml       # scripted answers for the fake: the triage features
├── fixtures/model-answer.yaml  # scripted answers for features/answer.feature
├── steps/answer.py           # the project's own step: an answer written from passages
├── features/triage.feature
├── features/triage-each.feature
├── features/triage-small.feature
├── features/triage-large.feature
├── features/answer.feature
└── tests/                    # test_triage.py, test_triage_large.py, test_answer.py, test_live.py
```

```gherkin
FEATURE: Triage support tickets

  WHEN the rows of data/tickets.csv are counted
    AS [count]
  AND each row of data/tickets.csv is classified by text as one of bug, billing, question into triaged.jsonl
    AS [triage]
  THEN {triage.output} is compared with data/labels.csv by id
    AS [score]
  AND {triage.counts} is judged with the rubric
    """
    Pass if no single label has more than two thirds of the tickets.
    """
    AS [verdict]
```

The same work, one ticket per pass, the shape a project uses when each ticket takes several steps of its own:

```gherkin
FEATURE: Triage support tickets, one at a time

  RUN [Triage ticket]
    AS [triage]
  THEN {triage.results} are written to triaged.jsonl
    AS [written]

  SCENARIO OUTLINE: Triage ticket
    WHEN {ticket.text} is classified as one of bug, billing, question
      AS [label]
    RETURN {label.label}

    PER [ticket] IN {input.tickets}
```

`{triage.results}` is the list of labels in the order of the tickets. A project whose passes do more returns a `File` from each pass, and `write_rows` writes the rows of every file.

The exact line syntax follows the core's [docs/04](https://github.com/iRavenIO/Skein/blob/main/docs/04-feature-language.md) as rewritten for 0.2.1; if a line above does not parse as written, the feature is adjusted to the language, never the other way, and the change is recorded.

Running it with OpenAI: `skein run features/triage.feature --driver model=skein_drivers_model.openai:OpenAIModel` with `SKEIN_DRIVERS__MODEL__API_KEY` set. The run log is in `logs/triage/<run-id>.jsonl`.

### The large example

`examples/ticket-triage/features/triage-large.feature`: an outline straight over the CSV, 500 rows per pass, and the parts joined.

```gherkin
FEATURE: Triage a large ticket file

  RUN [Triage part]
    AS [triage]
  THEN the files {triage.results} are joined into triaged.jsonl
    AS [joined]

  SCENARIO OUTLINE: Triage part
    WHEN each row of the part {part} is classified by text as one of bug, billing, question
      AS [classified]
    RETURN {classified.output}

    PER [part] IN {input.tickets}
      IN BATCHES OF 500
```

Its test generates a 20 000-row CSV in the copy of the example (the file must be inside the project), runs the 40 passes, and checks that a crash after pass 17 and a resume give the same output without asking the model about the rows of passes 1 to 17 (with the result cache off: the cache would answer them too).

### Grounded answers

`examples/ticket-triage/features/answer.feature` indexes six help pages (`index_documents`), finds the three best passages for each of six sampled tickets (`retrieve`), has the project's own step `steps/answer.py` write an answer from them, and judges it. The fake model needs its own script for it (`fixtures/model-answer.yaml`), given with `--driver model=fake:fixtures/model-answer.yaml`.
