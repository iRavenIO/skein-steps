# Stage 2 · The data steps

Result: the six steps of `skein-steps-data` that do not concern large sources, each with unit tests on a fake and a feature test on `LocalFiles`.

Read first: [docs/steps.md · Rules for every step here](../docs/steps.md#rules-for-every-step-here), [skein-steps-data](../docs/steps.md#skein-steps-data), core `docs/05-steps.md` and `docs/20-language-0.2.1.md` (validation rules, the result cache), `../Drivers/docs/files.md`.

---

### T2.1 · Read, count, list

Build: `read_rows.py`, `read_document.py`, `count_rows.py`, `list_files.py`, each created with `scripts/new.py step data <name>`, each one function decorated with the keyword of its line in docs/steps.md (`@given` or `@when`), with description, `params`, `examples` (keyword in capitals), `outputs`, and `drivers` naming only the capabilities it calls. Delete the template's `echo` step and its test.

Tests (per step): on a fake `files` driver; in a one-line feature on `LocalFiles` in `tmp_path`; `read_rows` on a file over `max_output_bytes` fails the line with the core's oversize reason; `read_document` on a list fails with `Result.fail`; `count_rows` on a generated 200 000-row CSV keeps memory flat (`tracemalloc`); the step is safe (check the plan).

Done when:
```console
uv run pytest packages/data -q
uv run skein lint packages/data
make check
```

---

### T2.2 · Write

Build: `write_rows.py`, a `@then` step.

Tests: every format by extension; a list whose items are `File`s (the `results` of an outline whose passes return files) is written as the rows of those files, in order, with a `None` item skipped; the written file is read back by `read_rows` in the same feature; a second run writes the same bytes; every example of every step in the package matches exactly one step of the package (no `P001`).

Done when:
```console
uv run pytest packages/data -q
uv run skein lint packages/data
make check
```

---

### T2.3 · Evaluate

Read: [docs/steps.md · Search and evaluation](../docs/steps.md#search-and-evaluation) (`evaluate`).

Build: `evaluate.py`, a `@then` step.

Details:
- Both files are streamed with `files.rows`; only the rows of `expected` are kept in memory, as a dict by key (labelled files are small). The report is written with `files.writer` as differences are found.
- Values are compared as text after `strip()` and `lower()`; a missing column in one file is not compared.

Tests: all equal (accuracy 1.0 per column, empty report); one difference in one column; a key missing from `output`; a key twice in either file; CSV against JSONL; the report's records; `skein catalog --format md` in a test project lists all six steps with examples (compare against a snapshot file in `packages/data/tests/`).

Done when:
```console
uv run pytest packages/data -q
uv run skein lint packages/data
make check
```
