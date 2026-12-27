# `packages/data/tests`

The tests of [`skein-steps-data`](../README.md). Each runs a step in a small project in a temporary folder.

## Contents

| File | What it is |
|---|---|
| [conftest.py](conftest.py) | A temporary project with `LocalFiles` |
| [catalog.md](catalog.md) | The expected output of `skein catalog` for this package |
| [test_catalog.py](test_catalog.py) | The catalog equals `catalog.md` |
| [test_read_rows.py](test_read_rows.py) | `read_rows` |
| [test_read_document.py](test_read_document.py) | `read_document` |
| [test_count_rows.py](test_count_rows.py) | `count_rows` |
| [test_list_files.py](test_list_files.py) | `list_files` |
| [test_index_files.py](test_index_files.py) | `index_files` |
| [test_write_rows.py](test_write_rows.py) | `write_rows` |
| [test_join_files.py](test_join_files.py) | `join_files` |
| [test_hash_chunk.py](test_hash_chunk.py) | `hash_chunk` |
| [test_combine_hashes.py](test_combine_hashes.py) | `combine_hashes` |
| [test_evaluate.py](test_evaluate.py) | `evaluate` |

## Rules here

- No network and no key.
- When a step is added or its description changes, update [catalog.md](catalog.md) in the same commit.

## Test

```console
uv run pytest packages/data -q
```
