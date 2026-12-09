# Stage 6 · Search

Result: `index_documents` and `retrieve` in `skein-steps-ai`, on the `search` driver, and a grounded answer in the ticket-triage example: each ticket is answered from the passages of a small set of help pages by a step of the project itself, and the answers are judged.

Read first: [docs/steps.md · Search and evaluation](../docs/steps.md#search-and-evaluation), `../Drivers/docs/search.md`, core `docs/20-language-0.2.1.md` (outlines, the result cache).

---

### T6.1 · `index_documents`

Build: `index_documents.py` with `scripts/new.py step ai index_documents`, a `@given` step with `cache=True`; `skein-drivers-search` added to the package's dependencies (docs/layout.md).

Details:
- `search.build` returns the index folder; the step returns `File(<folder>/terms.json)` as `index`, so the folder travels as one `File` like any output.
- `documents` is the number of paths given.

Tests: on a fake `search` (the call's arguments read from the fake's `calls`); in a feature on `LocalSearch` with five Markdown files in `tmp_path`: `index` exists and is in the run store; a second run with the cache on does not call `build`; the step is safe.

Done when:
```console
uv run pytest packages/ai -q -k index_documents
uv run skein lint packages/ai
make check
```

---

### T6.2 · `retrieve`

Build: `retrieve.py`, a `@given` step with `cache=True` and the parameter rule `k: required|int|min:1|max:50`.

Details:
- The query folder is the parent of `index`.
- `passages.md` holds each passage as `<passage source="…">`, its text, `</passage>`, in the order of the query; a passage's text is written as it is (no escaping), since it comes from the project's own documents.
- `best` is `""` when the query returns nothing; the file then holds nothing.

Tests: on a fake `search`: the file's content and order, `sources`, `best`; an empty result; `k = 0` fails the line before the step runs (the core's rule check, reason `failed`); in a feature on `LocalSearch`: the expected source is `best` for three known questions.

Done when:
```console
uv run pytest packages/ai -q -k retrieve
uv run skein lint packages/ai
make check
```

---

### T6.3 · A grounded answer in the example

Build, in `examples/ticket-triage/`:
- `docs/`: six short invented help pages in Markdown, two per label (no real product names).
- `features/answer.feature`, in the language of core 0.2.1:

```gherkin
FEATURE: Answer support tickets from the help pages

  GIVEN the documents docs/*.md
    AS [docs]
  RUN [Answer ticket]
    AS [answers]
  THEN {answers.results} are written to answers.jsonl

  SCENARIO OUTLINE: Answer ticket
    GIVEN the 3 passages about {ticket.text} from {docs.index}
      AS [passages]
    WHEN the answer to {ticket.text} is written from {passages.file}
      AS [answer]
    THEN {answer.answer} is judged with the rubric
      """
      Pass if the answer uses only facts from the passages.
      """
    RETURN {answer.answer}

    PER [ticket] IN {input.tickets}
      SAMPLE 6
```

- `steps/answer.py`: the **project's own step** `WHEN the answer to {text} is written from {passages:file}` (`@when`, `model: structured`, `cache=True`, outputs `answer: required|text|max:4000` and `page: required|text`). It is here, not in the package, because what a good answer is belongs to this project (docs/steps.md · What belongs in a package); its `SYSTEM` asks for an answer from the passages only, and the ticket goes inside a `<ticket>` tag. `skein.toml` adds `steps/` to `[use] steps`.
- The fake model's script answers these calls; `fixtures/model.yaml` gets the answers.
- `README.md`: a section "Grounded answers" of under 20 lines: what the feature does, how to run it, that `SAMPLE 6` keeps a trial run short and cheap.

Details:
- If a line above does not parse or match as written, adjust the feature to the language and the steps (never the other way) and record it in `docs/DECISIONS.md`.
- The ticket text reaches `retrieve` as a value (`{ticket.text}`, read by the worker from the CSV); the passages reach the model as a file.

Tests (`tests/test_answer.py`): the run passes on fakes; 6 passes, the same 6 tickets on two runs; `answers.jsonl` has 6 answers; the index is built once; a second run calls neither `search` nor `model` (the cache); `skein check` on the project has no problems.

Done when:
```console
uv run pytest examples/ticket-triage -q
make check
```
