# Adding a step

A step is one line of a Skein feature file, implemented in one Python file. Steps live in packages under `packages/`, grouped by what they are for (`data`, `ai`, …). The rules come from the core: [docs/05](https://github.com/iRavenIO/Skein/blob/main/docs/05-steps.md), [docs/04](https://github.com/iRavenIO/Skein/blob/main/docs/04-feature-language.md), [docs/18](https://github.com/iRavenIO/Skein/blob/main/docs/18-interface-and-packages.md).

## Steps

1. **Create the file** in an existing package:
   ```console
   uv run python scripts/new.py step ai summarize
   ```
   This writes `packages/ai/src/skein_steps_ai/summarize.py` and `packages/ai/tests/test_summarize.py` from the template, and registers the module in the package's `skein.steps` entry points. For a new group of steps, create a package first: `uv run python scripts/new.py package <name>`.
2. **Write the pattern**: the sentence after the keyword, with typed parameters (`{n:int}`, `{labels:list}`, `{f:file}`, …). Read it aloud in a feature line: it should say what happens. Check the catalog for a step that already does it: `uv run skein catalog`.
3. **Fill the fields**:
   - a docstring (the catalog's description) and `params` with one description per parameter;
   - `outputs` with types, `codes` for outcomes a feature routes on (`2: rejected`);
   - `drivers`: each driver binding name and exactly the capabilities the step calls. The step's safety follows from them;
   - `examples`: at least one real line;
   - `dry_outputs` when a dry run would skip the step (any capability that is not read-only, such as every `model` call).
4. **Write the body.** Everything the step needs arrives as a parameter; reach the world only through `ctx.drivers`; log with `ctx.log.info("…", field=value)`; return `Result(...)`. A file that may be large is streamed (`files.rows`, `files.writer`), never returned as an output.
5. **Write the tests**: on fakes for each outcome; one feature test through `run_feature`; a dry run when the step has `dry_outputs`.
6. **Generate the wiki page** and check everything:
   ```console
   uv run skein docs packages/* --out wiki/
   make check
   ```
7. **Open a pull request.** CI runs the same checks. Fill in the template.

## Versions and the interface

Every package declares `SKEIN_INTERFACE = 0` and has major version 0. Do not change either by hand: when the core's interface changes, every package here moves to the next major version together.

A change to an existing step that can break features (a changed pattern, a removed output, a changed code) needs a new major version of its package. Prefer adding a new step.

## What CI checks

| Check | Command |
|---|---|
| style and types | `ruff check`, `ruff format --check`, `mypy` |
| tests, no network | `pytest -m "not live"` |
| the interface rules `L001`–`L026` | `skein lint packages/* templates/*` |
| wiki pages up to date | `skein docs packages/* --out wiki/ --check` |
| `STEPS.md` up to date | a test compares it with `skein catalog --format md` |
| public lock file | `tests/test_lock_file.py` |
