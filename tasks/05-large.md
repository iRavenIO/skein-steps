# Stage 5 · Large sources

Result: the steps of [docs/steps.md · Large sources](../docs/steps.md#large-sources) and the large example. They are part of version 0.1.0 of both packages.

The core (Stage 11) and the `files` driver (Stage 3 of skein-drivers) already support large sources.

Read first: [docs/steps.md](../docs/steps.md) (all of it), `../Skein/docs/19-large-sources.md`, `../skein-drivers/docs/files.md · Large sources`.

---

### T5.1 · `index_rows`, `index_files`

Build: both steps with `scripts/new.py step data <name>`; no dependency change.

Tests: on a fake `files`; in a feature on `LocalFiles`: the output `Rows` has the right count and its `source` is in the run store; `index_files` over 5 000 generated files gives a `Rows` of 5 000 and the context stays under 2 KB for that output; both steps are safe.

Done when:
```console
uv run pytest packages/data -q -k index
uv run skein lint packages/data
make check
```

---

### T5.2 · `join_files`, `hash_chunk`, `combine_hashes`

Tests: `join_files` for jsonl, text, csv (header once), a header mismatch, mixed formats, 1 000 parts with flat memory; `hash_chunk` on chunks at the edges; a feature `Each piece in {inputs.video} … In chunks of 1 MB` over a generated 10 MB binary, `hash_chunk` per pass and `combine_hashes` after it, equals the value computed directly in the test.

Done when:
```console
uv run pytest packages/data -q
uv run skein lint packages/data
make check
```

---

### T5.3 · `classify_slice`

Build: the step, sharing its row loop with `classify_rows` in one module (move the loop, keep `classify_rows`'s behaviour and its tests unchanged).

Tests: the `classify_rows` tests that apply, on a slice; the output name contains `start`; a feature with `Each part … In batches of 50` over a 200-row file and a fake model: four passes, `results` is four `File`s, every row classified once.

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
- `examples/ticket-triage/features/triage-large.feature` and its test (20 000 generated rows in `tmp_path`, batches of 500, fake model): 40 passes, the joined output has 20 000 rows, a crash after pass 17 and a resume give the same output, and the run log has one `step.finished` per pass line.
- `examples/ticket-triage/README.md`: a short section on the large feature.
- `docs/steps.md`, `STEPS.md`, `wiki/` in sync.

Done when:
```console
uv run pytest -q
uv run skein docs packages/* --out wiki/ --check
make check
```
