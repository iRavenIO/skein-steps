<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../docs/logo/skein-white.svg">
  <img src="../../docs/logo/skein-ink.svg" alt="Skein" width="168">
</picture>

# skein-steps-data

Steps for [Skein](https://github.com/iRavenIO/Skein) that read, count, list, write, join and compare files, also files too large to load.

```skein
FLOW: Check the labels

  THEN data/labelled.csv is compared with data/right.csv by id
    AS [score]
  RETURN {score.accuracy}
```

```text
$ skein run flows/check.skein
flows/check.skein  1 line

ok       line 3  data/labelled.csv is compared with data/right.csv         0.6 s
                 by id
         [files] files
         compared

passed   1 line in 0.6 s
         returned value: {"label": 0.75}
         metrics: driver_calls 3, files_rows_read 8, files_rows_written 1
         see it with: skein show 20261225-054631-246a
```

## The files of this flow

`skein.toml` names the package, and the driver that reads the files:

```toml
[use]
steps = ["skein-steps-data"]

[drivers.files]
use = "skein_drivers_files:LocalFiles"
```

`data/labelled.csv` is the file to check:

```text
id,label
1,bug
2,billing
3,bug
4,question
```

`data/right.csv` has the right labels:

```text
id,label
1,bug
2,billing
3,question
4,question
```

## Install

```console
uv add "skein-steps-data @ git+https://github.com/iRavenIO/skein-steps#subdirectory=packages/data"
```

It brings the `files` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/files.md)).

## Settings

None is needed. A path in a flow begins at the folder of the project. To begin at another folder, name it:

```yaml
# config/drivers/files.yaml
root: data
```

## The steps

| Step | Line |
|---|---|
| [`read_rows`](../../wiki/step-read_rows.md) | `GIVEN the rows read from {data:file}` |
| [`read_document`](../../wiki/step-read_document.md) | `GIVEN the document {data:file}` |
| [`count_rows`](../../wiki/step-count_rows.md) | `WHEN the rows of {data:file} are counted` |
| [`list_files`](../../wiki/step-list_files.md) | `GIVEN the files matching {pattern}` |
| [`write_rows`](../../wiki/step-write_rows.md) | `THEN {rows:json} are written to {name}` |
| [`evaluate`](../../wiki/step-evaluate.md) | `THEN {output:file} is compared with {expected:file} by {key}` |
| [`index_files`](../../wiki/step-index_files.md) | `GIVEN an index of the files matching {pattern}` |
| [`join_files`](../../wiki/step-join_files.md) | `THEN the files {parts:files} are joined into {name}` |
| [`hash_chunk`](../../wiki/step-hash_chunk.md) | `WHEN {piece:chunk} is hashed` |
| [`combine_hashes`](../../wiki/step-combine_hashes.md) | `THEN the hashes {hashes:list} are combined` |

Every step here is safe to repeat. A step that writes a file puts it in the work directory of the run and gives it back as a `File`. If it fails, no half-written file is left.

What the steps give and refuse: [docs/steps.md](../../docs/steps.md#skein-steps-data).

## Test

```console
uv run pytest packages/data -q
uv run skein lint packages/data
```

The tests use the real driver, on files in a temporary folder.
