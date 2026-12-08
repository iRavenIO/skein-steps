# skein-steps wiki

This folder holds one page per step: `step-<name>.md`. The pages are **generated** by `skein docs` from the code: edit the step (pattern, docstring, `params`, examples), then run

```console
uv run skein docs packages/* --out wiki/
```

CI fails when a page is out of date. A hand-written addition to a page goes in `step-<name>.extra.md`.

No step is built yet; this page is replaced by the generated index when the first one is. The planned steps are listed in [docs/steps.md](../docs/steps.md).

How to add a step: [CONTRIBUTING.md](../CONTRIBUTING.md).
