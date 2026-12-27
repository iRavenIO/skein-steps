# `tests`

Tests of the repository as a whole: rules that hold across the packages. Tests of one package are in `packages/<p>/tests`.

## Contents

| File | What it is |
|---|---|
| [test_design.py](test_design.py) | The logo files are those of the design. No file holds a colour, no page a picture but the logo, and a diagram uses only the two class lines of the design. No code writes an escape code or asks whether there is a terminal |
| [test_examples.py](test_examples.py) | Every example line of every step matches that step and no other, with `WITH` where services share a sentence. Every step has a name of its own |
| [test_flow_language.py](test_flow_language.py) | Flows in examples and documents have no removed form, and their `RUN`, `GO`, `ON` and `WITH` lines have free text |
| [test_install_sources.py](test_install_sources.py) | Every uv source is a workspace member or a repository of `iRavenIO` on GitHub |
| [test_links.py](test_links.py) | Every link of a page to a file of this repository leads to one, and to a heading it has |
| [test_lock_file.py](test_lock_file.py) | `uv.lock` points only at public PyPI or `iRavenIO` repositories |
| [test_one_sentence.py](test_one_sentence.py) | A sentence that several services share: `WITH` chooses, and without it the line is `P052` |
| [test_new.py](test_new.py) | `scripts/new.py` makes a package and a step that lint and pass their tests. The README of the package begins with a flow that runs |
| [test_otherwise.py](test_otherwise.py) | The sample of docs/steps.md for `OTHERWISE` runs: with the file of the day, without it, and without both files |
| [test_readmes.py](test_readmes.py) | A README begins with the logo, one sentence, a flow and its output, and the flow gives this output when it runs. The README of every package has the same headings, and says of each step whether it is safe to repeat |
| [test_steps_md.py](test_steps_md.py) | `STEPS.md` is up to date, lists every step, and says of each whether it is safe |
| [test_trigger_writers.py](test_trigger_writers.py) | The trigger writers `github-actions` and `gitlab-ci` start a flow for each start step of `github` and `gitlab`, and name the token to set |
| [test_versions.py](test_versions.py) | Package metadata, modules and `uv.lock` agree about versions and the interface, and each package asks for drivers of interface 1 |

## How to use it

```console
uv run pytest tests -q
```

## Dependencies

The core, every package, `scripts/`, `templates/`, `pyproject.toml` and `uv.lock`. `make check` runs these tests as part of `pytest`.

## Rules here

- No network and no keys.
- When a version or a package changes on purpose, change the table in the matching test in the same commit. Do not remove a check to make it pass.

## Test

```console
uv run pytest tests -q
```
