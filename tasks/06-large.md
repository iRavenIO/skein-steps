# Stage 6 · Large sources

Result: `skein-steps-data` 0.2.0 and `skein-steps-ai` 0.2.0 with the steps of [docs/steps.md · Large sources](../docs/steps.md#large-sources-versions-020-of-both-packages), and the large example, on core 0.3.0 and `files` 0.2.0.

**Before the first task:** `../Skein` Stage 12 and `../skein-drivers` Stage 6 are done (`git -C ../Skein tag --list v0.3.0` and `git -C ../skein-drivers tag --list files-v0.2.0` print their tags). If not, go there first.

Read first: [docs/steps.md](../docs/steps.md) (all of it), `../Skein/docs/19-large-sources.md`, `../skein-drivers/docs/files.md · Large sources`.

---

### T6.1 · `index_rows`, `index_files`

Build: both steps with `scripts/new.py step data <name>`; dependencies `skein>=0.3,<1`, `skein-drivers-files>=0.2,<1`.

Tests: on a fake `files`; in a feature on `LocalFiles`: the output `Rows` has the right count and its `source` is in the run store; `index_files` over 5 000 generated files gives a `Rows` of 5 000 and the context stays under 2 KB for that output; both steps are safe.

Done when:
```console
uv run pytest packages/data -q -k index
uv run skein lint packages/data
make check
```

---

### T6.2 · `join_files`, `hash_chunk`, `combine_hashes`

Tests: `join_files` for jsonl, text, csv (header once), a header mismatch, mixed formats, 1 000 parts with flat memory; `hash_chunk` on chunks at the edges; a feature `Each piece in {inputs.video} … In chunks of 1 MB` over a generated 10 MB binary, `hash_chunk` per pass and `combine_hashes` after it, equals the value computed directly in the test.

Done when:
```console
uv run pytest packages/data -q
uv run skein lint packages/data
make check
```

---

### T6.3 · `classify_slice`

Build: the step, sharing its row loop with `classify_rows` in one module (move the loop, keep `classify_rows`'s behaviour and its tests unchanged).

Tests: the `classify_rows` tests that apply, on a slice; the output name contains `start`; a feature with `Each part … In batches of 50` over a 200-row file and a fake model: four passes, `results` is four `File`s, every row classified once.

Done when:
```console
uv run pytest packages/ai -q -k slice
uv run skein lint packages/ai
make check
```

---

### T6.4 · `ask_file`, and the limit of `ask`

Tests: `ask_file` with a 2 MB document and a fake model whose answer is 1 MB: the answer file has it all, the context only a path; the dry output; `ask` with an answer over 64 KiB fails with the message of docs/steps.md.

Done when:
```console
uv run pytest packages/ai -q -k ask
make check
```

---

### T6.5 · The large example, docs, versions

Build:
- `examples/ticket-triage/features/triage-large.feature` and its test (20 000 generated rows in `tmp_path`, batches of 500, fake model): 40 passes, the joined output has 20 000 rows, a crash after pass 17 and a resume give the same output, and the run log has one `step.finished` per pass line.
- `examples/ticket-triage/README.md`: a short section on the large feature.
- `docs/steps.md`, `STEPS.md`, `wiki/` in sync; both packages `0.2.0`; `CHANGELOG.md`; tags `data-v0.2.0`, `ai-v0.2.0`.
- `AGENTS.md` here and in `../Skein`: the 0.3.0 work is complete in all three repositories; what is next (S3) is not planned yet; stop and ask.

Done when:
```console
uv run pytest -q
uv run skein docs packages/* --out wiki/ --check
make check
git tag --list "*-v0.2.0"
```
