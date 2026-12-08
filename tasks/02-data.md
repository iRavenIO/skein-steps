# Stage 2 · The data steps

Result: the five steps of `skein-steps-data`, each with unit tests on a fake and a feature test on `LocalFiles`.

Read first: [docs/steps.md · skein-steps-data](../docs/steps.md#skein-steps-data), core `docs/05-steps.md`, `../skein-drivers/docs/files.md`.

---

### T2.1 · Read, count, list

Build: `read_rows.py`, `read_document.py`, `count_rows.py`, `list_files.py`, each created with `scripts/new.py step data <name>`, each one decorated function with description, `params`, `examples`, `outputs`, and `drivers` naming only the capabilities it calls. Delete the template's `echo` step and its test.

Tests (per step): on a fake `files` driver; in a one-line feature on `LocalFiles` in `tmp_path`; `read_rows` on a file over `max_output_bytes` fails the line with the core's oversize reason; `read_document` on a list fails with `Result.fail`; `count_rows` on a generated 200 000-row CSV keeps memory flat (`tracemalloc`); the step is safe (check the plan).

Done when:
```console
uv run pytest packages/data -q
uv run skein lint packages/data
make check
```

---

### T2.2 · Write

Build: `write_rows.py`.

Tests: every format by extension; the written file is read back by `read_rows` in the same feature; a second run writes the same bytes; `skein catalog --format md` in a test project lists all five steps with examples (compare against a snapshot file in `packages/data/tests/`).

Done when:
```console
uv run pytest packages/data -q
uv run skein lint packages/data
make check
```
