# Repository layout, packaging and checks

```text
skein-steps/
├── pyproject.toml              # uv workspace root, not a package
├── uv.lock
├── Makefile                    # make check
├── .github/workflows/ci.yml
├── docs/                       # steps.md and this file
├── tasks/
├── packages/
│   ├── data/
│   │   ├── pyproject.toml      # skein-steps-data: skein>=0.2,<0.3, skein-drivers-files>=0.1,<0.2
│   │   ├── src/skein_steps_data/   read_rows.py, read_document.py, count_rows.py, list_files.py, write_rows.py
│   │   └── tests/
│   └── ai/
│       ├── pyproject.toml      # skein-steps-ai: skein, skein-drivers-files, skein-drivers-model (no provider extra)
│       ├── src/skein_steps_ai/     ask.py, classify.py, extract.py, judge.py, classify_rows.py
│       └── tests/
└── examples/
    └── ticket-triage/          # a Skein project, not a package
```

Entry points: each package registers its step modules in the group `skein.steps` ([core docs/13](https://github.com/iRavenIO/Skein/blob/main/docs/13-project-structure.md#entry-points-in-pyprojecttoml)).

## Dependencies during development

```toml
# pyproject.toml (workspace root)
[tool.uv.sources]
skein = { path = "../Skein", editable = true }
skein-drivers-files = { path = "../skein-drivers/packages/files", editable = true }
skein-drivers-model = { path = "../skein-drivers/packages/model", editable = true }
```

The example's tests install the `openai` extra only for the optional live test. CI checks out all three repositories side by side, as in skein-drivers (`SKEIN_REPO_TOKEN` must read both private repositories).

## Rules

- A step package depends on driver **contracts** (for types such as `Completion`), never on a provider SDK.
- Tests use `skein.testing.run_feature` with fakes from the drivers' fixtures or the test's own, and `LocalFiles` with a `tmp_path` root. No network, except tests marked `live`.
- Every step has a description, parameter descriptions, at least one example line, and `dry_outputs` when it uses `model`. `skein catalog` must show them all.
- Python 3.11+, `mypy --strict` on `packages/*/src`.
- Lock against public PyPI only.

## `make check`

```console
uv run ruff check .
uv run ruff format --check .
uv run mypy packages/data/src packages/ai/src
uv run mypy packages/*/tests examples/ticket-triage/tests
uv run pytest -q
```
