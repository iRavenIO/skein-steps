# Stage 5 · Large sources

Result: the steps of [docs/steps.md · Large sources](../docs/steps.md#large-sources) and the large example. They are part of version 0.1.0 of both packages.

The core (Stages 11 and 13) and the `files` driver (Stage 3 of skein-drivers) already support large sources. An outline over a list file needs no step to index it: the core does it (`PER [row] IN {input.file}`).

Read first: [docs/steps.md](../docs/steps.md) (all of it), `../Core/docs/19-large-sources.md`, `../Drivers/docs/files.md · Large sources`.

---

### T5.1 · `index_files`

Build: the step with `scripts/new.py step data index_files`, a `@given` step; no dependency change. (`index_rows` of the 0.2.0 plan is not built: the core indexes list files itself.)

Tests: on a fake `files`; in a feature on `LocalFiles`: an outline `PER [file] IN {files.rows}` over 5 000 generated files runs 5 000 passes, each with one path as `{file}`; the context stays under 2 KB for the step's output; the step is safe.

Done when:
```console
uv run pytest packages/data -q -k index
uv run skein lint packages/data
make check
```

---

### T5.2 · `join_files`, `hash_chunk`, `combine_hashes`

Tests: `join_files` for jsonl, text, csv (header once), a header mismatch, mixed formats, 1 000 parts with flat memory; `hash_chunk` on chunks at the edges; a feature with an outline `PER [piece] IN {input.video}` and `IN CHUNKS OF 1 MB` over a generated 10 MB binary, `hash_chunk` per pass, and `combine_hashes` on the outline's `results` after it, equals the value computed directly in the test; `join_files` skips a `None` part of a failed pass and logs a warning.

Done when:
```console
uv run pytest packages/data -q
uv run skein lint packages/data
make check
```

---

### T5.3 · `classify_slice`

Build: the step, a `@when` step with `cache=True`, sharing its row loop with `classify_rows` in one module (move the loop, keep `classify_rows`'s behaviour and its tests unchanged).

Tests: the `classify_rows` tests that apply, on a slice; the output name contains `start`; a feature with an outline `PER [part] IN {input.tickets}` and `IN BATCHES OF 50` over a 200-row CSV and a fake model: four passes, `results` is four `File`s, every row classified once; every example of the package matches exactly one step.

Done when:
```console
uv run pytest packages/ai -q -k slice
uv run skein lint packages/ai
make check
```

---

### T5.4 · `ask_file`, and the limit of `ask`

Tests: `ask_file` with a 2 MB document and a fake model whose answer is 1 MB: the answer file has it all, the context only a path; the dry output; `ask` with an answer over 64 KiB fails with the message of docs/steps.md.

Done when:
```console
uv run pytest packages/ai -q -k ask
make check
```

---

### T5.5 · The large example, docs

Build:
- `examples/ticket-triage/features/triage-large.feature` as in docs/steps.md, and its test (20 000 generated rows in `tmp_path`, given as `--input tickets=…`, batches of 500, fake model): 40 passes, the joined output has 20 000 rows, a crash after pass 17 and a resume give the same output without asking the model again for passes 1 to 17, and the run log has one `pass.finished` record per pass.
- `examples/ticket-triage/README.md`: a short section on the large feature.
- `docs/steps.md`, `STEPS.md`, `wiki/` in sync.

Done when:
```console
uv run pytest -q
uv run skein docs packages/* --out wiki/ --check
make check
```
