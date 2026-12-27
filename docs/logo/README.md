# `docs/logo`

The logo of Skein, for the first line of a README.

| File | For |
|---|---|
| `skein-ink.svg` | a light ground |
| `skein-white.svg` | a dark ground |

Both are unchanged copies of the files in `design/iraven/logo/` of the workspace. Do not edit them here: [tests/test_design.py](../../tests/test_design.py) knows their SHA-256. When the design changes, copy the new files and write their new sums into that test.

A README takes them with a `picture` element, and GitHub shows the one for the reader's light or dark page. The README of a package writes the paths as `../../docs/logo/…`. The README of a folder has no logo.

## Test

```console
uv run pytest tests/test_design.py -q
```
