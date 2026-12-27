# Adding a step

A step is one line of a Skein flow file, implemented in one Python file. Steps live in packages under `packages/`, grouped by what they are for (`data`, `ai`, …). The rules come from the core: [docs/05](https://github.com/iRavenIO/Skein/blob/main/docs/05-steps.md), [docs/04](https://github.com/iRavenIO/Skein/blob/main/docs/04-flow-language.md), [docs/18](https://github.com/iRavenIO/Skein/blob/main/docs/18-interface-and-packages.md).

## Steps

0. **Ask whether it belongs here.** A package step is one that many projects would write the same way. Logic that belongs to one problem goes in that project's `steps/` folder instead ([docs/steps.md · What belongs in a package](docs/steps.md#what-belongs-in-a-package)).
1. **Create the file** in an existing package:
   ```console
   uv run python scripts/new.py step ai summarize
   ```
   This writes `packages/ai/src/skein_steps_ai/summarize.py` and `packages/ai/tests/test_summarize.py` from the template, and registers the module in the package's `skein.steps` entry points. For a new group of steps, create a package first: `uv run python scripts/new.py package <name>`.
2. **Choose the keyword and write the pattern**: `@given` for what is there, `@when` for an action, `@then` for a result. The pattern is the sentence after the keyword, with typed parameters (`{n:int}`, `{labels:list}`, `{f:file}`, …), in the passive when the step acts on a value (`{text} is classified as one of {labels:list}`). Read it aloud in a flow line, keyword in capitals: it should say what happens. Check the catalog for a step that already does it: `uv run skein catalog`.
3. **Fill the fields**:
   - a docstring (the catalog's description) and `params` with one description per parameter;
   - `outputs` with types, or with validation rules when their shape is fixed (`"score": "required|number|min:0|max:1"`); `rules` for parameters with a fixed shape; `codes` for outcomes a flow routes on (`2: rejected`);
   - `cache=True` when the step calls a model or a search: its result depends only on its parameters;
   - `drivers`: each driver binding name and exactly the capabilities the step calls. The step's safety follows from them;
   - `examples`: at least one real line;
   - `dry_outputs` when a dry run would skip the step (any capability that is not read-only, such as every `model` call).
4. **Write the body.** Everything the step needs arrives as a parameter; reach the world only through `ctx.drivers`; log with `ctx.log.info("…", field=value)`; return `Result(...)`. A file that may be large is streamed (`files.rows`, `files.writer`), never returned as an output.
5. **Write the tests**: on fakes for each outcome; one flow test through `run_flow`; a dry run when the step has `dry_outputs`.
6. **Generate the wiki page** and check everything:
   ```console
   uv run skein docs packages/* --out wiki/
   make check
   ```
7. **Open a pull request.** Run `make check` first: it is the gate, because the workflow on GitHub runs only when someone starts it by hand. Fill in the template.

## Versions and the interface

Every package declares `SKEIN_INTERFACE = 1` and depends on `skein-core>=0.9,<2`. Do not change either for one package: when the core's interface changes, every package here moves together. The version of a package is its own and does not follow the interface.

A change to an existing step that can break flows (a changed pattern, a removed output, a changed code) needs a new major version of its package, or a new minor version while the major version is 0. Prefer adding a new step.

## What CI checks

| Check | Command |
|---|---|
| style and types | `ruff check`, `ruff format --check`, `mypy` |
| tests, no network | `pytest -m "not live"` |
| the interface rules `L001`–`L026` | `skein lint packages/* templates/*` |
| wiki pages up to date | `skein docs packages/* --out wiki/ --check` |
| `STEPS.md` up to date | a test compares it with `skein catalog --format md` |
| the flow of each README gives the output on the page | `tests/test_readmes.py`; `scripts/readme.py <folder>` writes a new output |
| pages without colours, pictures and broken links | `tests/test_design.py`, `tests/test_links.py` |
| public lock file | `tests/test_lock_file.py` |
