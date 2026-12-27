<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-white.svg">
  <img src="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-ink.svg" alt="Skein" width="168">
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
uv add skein-steps-data    # or: pip install skein-steps-data
```

It brings the `files` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/files.md)).

## Settings

None is needed. A path in a flow begins at the folder of the project. The settings of the [files driver](https://github.com/iRavenIO/skein-drivers/blob/main/docs/files.md), in `config/drivers/files.yaml`:

| Setting | Default | What it is |
|---|---|---|
| `root` | `.` | the folder where relative paths begin, from the folder of the project |
| `encoding` | `utf-8` | of every text format |
| `snapshot` | `true` | an index keeps a copy of the file; with `false` every read of a part checks the file for changes |

## The steps

| Step | Line |
|---|---|
| [`read_rows`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-read_rows.md) | `GIVEN the rows read from {data:file}` |
| [`read_document`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-read_document.md) | `GIVEN the document {data:file}` |
| [`count_rows`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-count_rows.md) | `WHEN the rows of {data:file} are counted` |
| [`list_files`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-list_files.md) | `GIVEN the files matching {pattern}` |
| [`write_rows`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-write_rows.md) | `THEN {rows:json} are written to {name}` |
| [`evaluate`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-evaluate.md) | `THEN {output:file} is compared with {expected:file} by {key}` |
| [`index_files`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-index_files.md) | `GIVEN an index of the files matching {pattern}` |
| [`join_files`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-join_files.md) | `THEN the files {parts:files} are joined into {name}` |
| [`hash_chunk`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-hash_chunk.md) | `WHEN {piece:chunk} is hashed` |
| [`combine_hashes`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-combine_hashes.md) | `THEN the hashes {hashes:list} are combined` |

What each step does:

- `read_rows`: Give every item of a list file. For small files: the outputs are limited to `max_output_bytes`; for large files run an outline over the file. Gives `rows`.
- `read_document`: Give the mapping in a JSON or YAML file. A file that holds a list is for `read_rows`. Gives `document`.
- `count_rows`: Count the items of a list file by streaming it: memory does not grow with the file. Gives `count`.
- `list_files`: Give the sorted paths of the files that match a glob. Gives `paths`.
- `write_rows`: Write a list to a file in the work directory; the format follows the extension. Gives `file`, `count`.
- `evaluate`: Compare an output file with a labelled file. Rows are matched by `key`; every other column that both files have is compared as trimmed lower-case text. Gives the accuracy of each column, and a report of every difference and every key the output lacks. Gives `accuracy`, `rows`, `missing`, `report`.
- `index_files`: List the files that match a glob, write their sorted paths one per line, and give the index of that list: a list of 100 000 files never enters the context, and an outline over `{<name>.rows}` gets one path per pass. Gives `rows`, `count`.
- `join_files`: Stream the parts, in order, into one file in the work directory: jsonl and text line by line; csv and tsv with the header of the first part written once (a part with another header fails); json as one array. All parts and the name must have one format. Gives `output`, `count`.
- `hash_chunk`: Give the SHA-256 (hex) of the bytes of a chunk, read in blocks. Gives `sha256`.
- `combine_hashes`: Give the SHA-256 of the chunk hashes joined in order. It is a hash of the list of chunk hashes, not the SHA-256 of the file itself: two files with the same chunks have the same combined hash, and a file cut in other chunks has another. Gives `sha256`.

Every step here is safe to repeat. A step that writes a file puts it in the work directory of the run and gives it back as a `File`. If it fails, no half-written file is left.

What the steps give and refuse: [docs/steps.md](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#skein-steps-data).

## Limits

- All outputs of a line may have 1 MiB (`max_output_bytes`). `read_rows` and `list_files` give their whole list: for a large one, use an outline over the file or `index_files`.
- `evaluate` holds the labelled file in memory. It compares values as trimmed, lower-case text, and ignores a row that the labelled file does not have.
- `join_files` needs one format for all parts and the name. It cannot join YAML.
- `combine_hashes` hashes the list of chunk hashes. It is not the SHA-256 of the file.

## Faults

| What you see | What to do |
|---|---|
| `<file> holds a list, not a mapping; use the rows of it instead` | Use `read_rows`. |
| `row 2 of <file> has no column 'id'` | Name a column that both files have. |
| `the key '1' is twice in <file>` | Make the key column unique. |
| `'out/a.csv' is not a file name; give a name, not a path` | Give the name only. The file goes to the work directory of the run. |
| `a hash is missing: a pass of the outline failed` | Fix the failed pass and run `skein resume`. |
| A line fails because its outputs are too large | Run an outline over the file, or use `index_files`. |

## Test

From a clone of the repository:

```console
uv run pytest packages/data -q
uv run skein lint packages/data
```

The tests use the real driver, on files in a temporary folder.
