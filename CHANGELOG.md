# Changelog

Each package has its own version; this repository tags them `data-v0.1.0`, `ai-v0.1.0` and `ai-v0.2.0`. All are built for the core's version 0.2.1 (interface 0).

## 0.2.0

### skein-steps-ai 0.2.0

- `describe_image`: `WHEN the image {image:file} is described`, with an optional doc string that says what to describe.
- `label_image`: `WHEN the image {image:file} is labelled as one of {labels:list}`.
- `read_image`: `WHEN {fields:list} are read from the image {image:file}`.
- `transcribe`: `WHEN the audio {audio:file} is transcribed`, on the new `speech` driver.
- `speak`: `WHEN {text} is spoken into {name}`, text to speech on the `speech` driver.
- Needs `skein-drivers-model` 0.2.0 (images, `speech`).

## 0.1.0

### skein-steps-data 0.1.0

- Read and count: `read_rows`, `read_document`, `count_rows`, `list_files`. Write: `write_rows`, `join_files`. Compare with labelled data: `evaluate`.
- For large sources: `index_files`, `hash_chunk`, `combine_hashes`.
- Every step is safe. A line that fails inside a writer leaves no half-written file.

### skein-steps-ai 0.1.0

- `ask`, `classify`, `extract`, `judge` (code 2 when the rubric is not met), `classify_rows`, `classify_slice`, `ask_file`, `index_documents`, `retrieve`.
- Every value from data goes into a prompt inside a tag; each step's `SYSTEM` can be overridden by a subclass in the project. Steps that call a model or a search are cached and skipped by a dry run.

### Repository

- A uv workspace, `make check` (style, types, tests without network, `skein lint`, `skein docs --check`, `STEPS.md`), the template and `scripts/new.py`.
- The `ticket-triage` example: a triage of 24 tickets, one at a time, a large file (20 000 rows, resumable), grounded answers from help pages, and a live test.
- Needs two changes in the core: iRavenIO/Skein#9 (a fake builds `list[Passage]`) and #10 (`File` and `Rows` in `dry_outputs`).
