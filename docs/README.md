# `docs`

The written rules of this repository: what each step does, why it was built that way, and how the repository is laid out. The code follows these pages. [wiki/](../wiki/Home.md) (one page per step) and [STEPS.md](../STEPS.md) are generated from the code; these pages are written by hand.

## Contents

| File | What it is |
|---|---|
| [steps.md](steps.md) | The reference of the steps: rules for every step, lines, capabilities, outputs, behaviour, and the ticket-triage example |
| [questions.md](questions.md) | Questions that people ask, with the answer first |
| [DECISIONS.md](DECISIONS.md) | Questions that came up while building, with the answer and the reason |
| [layout.md](layout.md) | The workspace, packaging, dependency sources and checks |
| [logo/](logo/README.md) | The logo, for a light and for a dark ground |

## How to use it

- To use a step, read [steps.md](steps.md), or ask the catalog of a project for one line per step:

  ```console
  cd examples/ticket-triage && uv run skein catalog
  ```

- To change what a step does, change [steps.md](steps.md) first, then the code.
- To learn why something is as it is, search [DECISIONS.md](DECISIONS.md).

## Dependencies

- These pages link to the documentation of the core ([Skein](https://github.com/iRavenIO/Skein)) and of the drivers ([skein-drivers](https://github.com/iRavenIO/skein-drivers)).

## Rules here

- A decision that the pages did not settle gets a row in [DECISIONS.md](DECISIONS.md), so it is not asked twice.
- Do not edit generated pages; change the step and generate them again.

## Test

The tests check the look and the links of every page. After a change to a step, check the generated pages too:

```console
uv run pytest tests/test_design.py tests/test_links.py -q
uv run skein docs packages/* --out wiki/ --check
uv run python scripts/steps_md.py --check
```
