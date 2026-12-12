# Stage 9 · Text to speech

Result: a step that turns text into an audio file, on the `speak` capability of the drivers' Stage 10.

**Before the first task:** the drivers' T10.3 must be done (`Speech.speak`).

Read first: [docs/steps.md](../docs/steps.md) (Images and audio); in the drivers, `docs/speech.md`.

---

### T9.1 · `speak`

Build: `speak.py`: `WHEN {text} is spoken into {name}`; `speech: speak` writes `ctx.workdir/<name>`; outputs `audio: File`, `bytes: int`; `cache=True`; dry outputs `audio: File("<name>")` is not possible (the name is a parameter), so `audio: File("speech.mp3")`, `bytes: 0`. The rows of docs/steps.md first.

Tests (fakes): the call carries the text and the target in `ctx.workdir`; a name with a folder in it fails; the dry run; the wiki page.

Done when:
```console
uv run pytest packages/ai -q
uv run skein lint packages/ai
make check
```

### T9.2 · Version 0.2.0

Build: `skein-steps-ai` 0.2.0 (`pyproject.toml`, `__version__`), CHANGELOG, `STEPS.md`, README, AGENTS.md.

Done when:
```console
uv run skein docs packages/* --out wiki/ --check
make check
make -C .. check-all
```
