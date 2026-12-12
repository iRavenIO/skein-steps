# skein-steps-data

Data steps for [Skein](https://github.com/iRavenIO/Skein): read, count, list, write, join and compare files, and the steps that large files need. They use the `files` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers)).

## Install

```console
pip install skein-steps-data skein-drivers-files
```

```toml
# skein.toml
[use]
steps = ["skein-steps-data"]

[drivers.files]
use = "skein_drivers_files:LocalFiles"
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

```gherkin
FEATURE: Count and compare

  WHEN the rows of data/tickets.csv are counted
    AS [count]
  THEN {triage.output} is compared with data/labels.csv by id
    AS [score]
```

Every step is safe (retried, re-run on resume). A step that writes a file puts it in the work directory and gives it back as a `File`; a step that fails inside a writer leaves no half-written file. The list of every step, with its parameters and outputs: [STEPS.md](../../STEPS.md); the rules: [docs/steps.md](../../docs/steps.md).
