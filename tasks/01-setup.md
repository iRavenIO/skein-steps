# Stage 1 · Setup

Read first: [docs/layout.md](../docs/layout.md), `../skein-drivers/tasks/01-setup.md` (the same setup, done once already: copy its shape, not its content).

---

### T1.1 · The workspace

Build:
- Root `pyproject.toml`: uv workspace with members `packages/*`, the three path sources of docs/layout.md, dev tools and tool config as in skein-drivers, mypy strict on `skein_steps_*`.
- `packages/data` and `packages/ai`: `pyproject.toml` with dependencies and an empty `skein.steps` entry point group (filled as steps are added), `README.md`, `src/<package>/__init__.py` with `__version__ = "0.1.0.dev0"`, `py.typed`, `tests/test_import.py`.
- `Makefile`, `docs/DECISIONS.md`, `uv.lock` (public PyPI), `tests/test_lock_file.py`.

Done when:
```console
uv sync --all-extras
make check
```

---

### T1.2 · CI

Build: `.github/workflows/ci.yml` as in skein-drivers, checking out `Skein`, `skein-drivers` and this repository side by side.

Done when:
```console
make check
```
