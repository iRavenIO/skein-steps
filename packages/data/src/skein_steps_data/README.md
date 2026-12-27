# `skein_steps_data`

The importable code of the package [`skein-steps-data`](../../README.md).

## Contents

| File | What it is |
|---|---|
| [read_rows.py](read_rows.py) | Step `GIVEN the rows read from {data:file}` |
| [read_document.py](read_document.py) | Step `GIVEN the document {data:file}` |
| [count_rows.py](count_rows.py) | Step `WHEN the rows of {data:file} are counted` |
| [list_files.py](list_files.py) | Step `GIVEN the files matching {pattern}` |
| [index_files.py](index_files.py) | Step `GIVEN an index of the files matching {pattern}` |
| [write_rows.py](write_rows.py) | Step `THEN {rows:json} are written to {name}` |
| [join_files.py](join_files.py) | Step `THEN the files {parts:files} are joined into {name}` |
| [hash_chunk.py](hash_chunk.py) | Step `WHEN {piece:chunk} is hashed` |
| [combine_hashes.py](combine_hashes.py) | Step `THEN the hashes {hashes:list} are combined` |
| [evaluate.py](evaluate.py) | Step `THEN {output:file} is compared with {expected:file} by {key}` |
| [failing.py](failing.py) | Shared code: `Failed`, which aborts a file writer so no half-written file is left |
| [\_\_init\_\_.py](__init__.py) | The package, its `SKEIN_INTERFACE` and its version |
| [py.typed](py.typed) | Says that the package ships type hints |

## Dependencies

`skein-core` and the contract `Files` of `skein-drivers-files`.

## Rules here

- One step per module, registered in [pyproject.toml](../../pyproject.toml) under `[project.entry-points."skein.steps"]`.
- A step reaches files only through the `files` driver, and writes only to the work directory.
- A file that may be large is streamed, never returned as an output.

## Test

```console
uv run pytest packages/data -q
uv run skein lint packages/data
```
