# `docs/logo`

The logo of Skein, for the first line of a README.

| File | For |
|---|---|
| `skein-ink.svg` | a light ground |
| `skein-white.svg` | a dark ground |

Do not edit them: [tests/test_design.py](../../tests/test_design.py) checks their SHA-256. A new logo file needs its new sum in that test.

A README takes them with a `picture` element, and GitHub shows the one for the reader's light or dark page. The README of a package goes to PyPI, so it writes the full addresses of the two files. The README of a folder has no logo.

## Test

```console
uv run pytest tests/test_design.py -q
```
