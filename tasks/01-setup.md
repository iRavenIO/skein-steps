# Stage 1 · Setup

Read first: [docs/layout.md](../docs/layout.md), [CONTRIBUTING.md](../CONTRIBUTING.md), `templates/package/`, `../Skein/docs/18-interface-and-packages.md`, `../skein-drivers/tasks/01-setup.md` (the same setup, done once already: copy its shape, not its content).

---

### T1.1 · The workspace

Build:
- Root `pyproject.toml`: uv workspace with members `packages/*`, the three path sources of docs/layout.md, dev tools and tool config as in skein-drivers, mypy strict on `skein_steps_*`.
- `packages/data` and `packages/ai`, created with `uv run python scripts/new.py package data` and `... package ai`, then the dependencies of docs/layout.md. Each keeps the template's `echo` step until its first real step exists; T2.1 and T3.1 delete it.
- `Makefile` exactly as docs/layout.md, `docs/DECISIONS.md`, `uv.lock` (public PyPI), `tests/test_lock_file.py`.
- `wiki/` regenerated with `skein docs`.

Details:
- `templates/package` must pass `make check` first; if the core's API differs from what it assumes, fix the template and record it in `docs/DECISIONS.md`.

Done when:
```console
uv sync --all-extras
make check
```

---

### T1.2 · CI

The workflow exists already. Build:
- Make it run exactly the commands of `make check`.
- `tests/test_new.py`: `scripts/new.py package` and `step` in a copy of the layout in `tmp_path`; the result passes `skein lint` and `pytest`.

Done when:
```console
make check
```
