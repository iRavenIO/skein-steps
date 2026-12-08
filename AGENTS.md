# Instructions for coding agents

This repository holds the first step packages of [Skein](https://github.com/iRavenIO/Skein): `data` and `ai`, and the `ticket-triage` example. It is planned, not built: no code exists yet.

## Where this fits

Across repositories (order of work, shared rules, prerequisites): see [../AGENTS.md](../AGENTS.md). The core and the drivers must be done first.

## Start here

1. Check that `../Core/tasks/STATUS.md` and `../Drivers/tasks/STATUS.md` are fully ticked. If not, go there first and follow their `AGENTS.md`.
2. Read `README.md`, `CONTRIBUTING.md`, `docs/layout.md`, `docs/steps.md`; in the core `docs/04`, `docs/05`, `docs/12`, `docs/17`, `docs/18`, `docs/19`; in the drivers `docs/files.md` and `docs/model.md`. The docs are the specification.
3. Read `tasks/README.md` and follow its rules exactly.
4. Take the first unchecked task in `tasks/STATUS.md`, do it, repeat until all are checked. Then stop.

## The short version of the rules

- One task at a time, in order. Done means its "Done when" commands pass.
- The docs decide. If code and docs disagree, the code is wrong.
- Never weaken or delete a test to make it pass. No network outside tests marked `live`.
- Steps depend on driver contracts, never on a provider SDK.
- Packages and steps come from `scripts/new.py`; every package passes `skein lint` and has up-to-date wiki pages (`skein docs`).
- After each task: `make check`, tick it, write `tasks/reports/T<id>.md`, commit with the task id first.
- Unclear or wrong design: smallest decision that fits the docs, recorded in `docs/DECISIONS.md`.

## Commands

```console
uv sync --all-extras
make check
uv run pytest packages/data -q
uv run pytest packages/ai -q
uv run pytest examples/ticket-triage -q
```
