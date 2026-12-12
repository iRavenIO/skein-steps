# Stage 8 · Images and audio

Result: four steps in `skein-steps-ai` for images and recordings: describe an image, label it as one of a list, read fields from it, and transcribe an audio file.

**Before the first task:** the drivers' Stage 8 must be done (`../Drivers/tasks/STATUS.md`, T8.1 to T8.8 ticked): `Model` takes `images`, and the `speech` driver exists.

Read first: [docs/steps.md](../docs/steps.md) (Images and audio, Rules for every step here); in the drivers, `docs/model.md` (Images) and `docs/speech.md`.

---

### T8.1 · `describe_image`

Build: `describe_image.py`, a class step as docs/steps.md says; `model.complete(prompt, system=SYSTEM, images=[path])`. Fixtures: the package's `tests/media/` gets a small PNG.

Tests (fakes): the call carries the image's path and the doc string inside a tag; without a doc string the prompt asks for the whole image; an answer over 64 KiB fails; the rule on `description`; the dry run; the wiki page.

Done when:
```console
uv run pytest packages/ai -q
uv run skein lint packages/ai
make check
```

### T8.2 · `label_image`

Build: `label_image.py`, sharing the label schema and checks with `classify` (`prompts.py`).

Tests: as for `classify` (bad labels, a label outside the list), and the image's path in the call.

Done when:
```console
uv run pytest packages/ai -q
make check
```

### T8.3 · `read_image`

Build: `read_image.py`, sharing the schema with `extract` (move `schema` to `prompts.py` as `fields_schema`).

Tests: as for `extract` (bad fields, an answer that is not an object, missing fields become `""`), and the image's path in the call.

Done when:
```console
uv run pytest packages/ai -q
make check
```

### T8.4 · `transcribe`

Build: `transcribe.py`; `speech.transcribe(path, prompt=doc string)`, `files.write` of `transcript.txt`. The package's `pyproject.toml` and docs name the `speech` binding.

Tests (fakes): the outputs; a text over 64 KiB gives `text: ""` and a warning, and the file has all of it; the doc string goes as `prompt`; a `DriverError` from the driver fails the line; the dry run.

Done when:
```console
uv run pytest packages/ai -q
uv run skein lint packages/ai
make check
```

### T8.5 · Docs, catalog, a live test

Build: `STEPS.md`, the wiki pages (`skein docs`), the catalog snapshot, the package README, CHANGELOG under "Unreleased". A test project in the package runs a feature with all four steps on fakes. Live tests for the four steps (marked `live`, skipped without the variables of their bindings, never run by `make check`). The ticket-triage example is not changed: no feature of it needs images or audio.

Done when:
```console
uv run pytest -q
uv run skein docs packages/* --out wiki/ --check
make check
make -C .. check-all
```
