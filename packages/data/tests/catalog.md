# Steps

## Task

### combine_hashes

    THEN the hashes {hashed.results} are combined

Give the SHA-256 of the chunk hashes joined in order. It is a hash of the list of chunk

| Parameter | Type | Description |
|---|---|---|
| hashes | list | The hashes to combine, in order: the results of an outline of `hash_chunk`. |

| Output | Type |
|---|---|
| sha256 | str |

- Codes: 0 ok, 1 failed
- Drivers: none
- Safe: yes
- Id: `skein_steps_data.combine_hashes:combine_hashes`

### count_rows

    WHEN the rows of data/tickets.csv are counted

Count the items of a list file by streaming it: memory does not grow with the file.

| Parameter | Type | Description |
|---|---|---|
| data | file | The list file to count. |

| Output | Type |
|---|---|
| count | int |

- Codes: 0 ok, 1 failed
- Drivers: files (rows)
- Safe: yes
- Id: `skein_steps_data.count_rows:count_rows`

### evaluate

    THEN {triage.output} is compared with data/labels.csv by id

Compare an output file with a labelled file. Rows are matched by `key`; every other

| Parameter | Type | Description |
|---|---|---|
| output | file | The file to check: CSV, TSV or JSONL. |
| expected | file | The labelled file, with the right values. |
| key | str | The column that matches a row of one file with a row of the other. |

| Output | Type |
|---|---|
| accuracy | dict |
| rows | int |
| missing | int |
| report | File |

- Codes: 0 ok, 1 failed
- Drivers: files (rows, writer)
- Safe: yes
- Id: `skein_steps_data.evaluate:evaluate`

### hash_chunk

    WHEN {piece} is hashed

Give the SHA-256 (hex) of the bytes of a chunk, read in blocks.

| Parameter | Type | Description |
|---|---|---|
| piece | chunk | The chunk to hash: the item of an outline with `IN CHUNKS OF`. |

| Output | Type |
|---|---|
| sha256 | str |

- Codes: 0 ok, 1 failed
- Drivers: files (read_range)
- Safe: yes
- Id: `skein_steps_data.hash_chunk:hash_chunk`

### index_files

    GIVEN an index of the files matching data/scans/**/*.png

List the files that match a glob, write their sorted paths one per line, and give the

| Parameter | Type | Description |
|---|---|---|
| pattern | str | A glob, relative to the `root` of the files driver; `**` for any depth. |

| Output | Type |
|---|---|
| rows | Rows |
| count | int |

- Codes: 0 ok, 1 failed
- Drivers: files (list, write, index)
- Safe: yes
- Id: `skein_steps_data.index_files:index_files`

### join_files

    THEN the files {triage.results} are joined into triaged.jsonl

Stream the parts, in order, into one file in the work directory: jsonl and text line

| Parameter | Type | Description |
|---|---|---|
| parts | files | The files to join, in order: for example the results of an outline whose passes return files. A failed pass (null) is skipped. |
| name | str | The name of the file to write, not a path. Its extension is the format of the parts. |

| Output | Type |
|---|---|
| output | File |
| count | int |

- Codes: 0 ok, 1 failed
- Drivers: files (rows, writer)
- Safe: yes
- Id: `skein_steps_data.join_files:join_files`

### list_files

    GIVEN the files matching docs/*.md

Give the sorted paths of the files that match a glob.

| Parameter | Type | Description |
|---|---|---|
| pattern | str | A glob, relative to the `root` of the files driver; `**` for any depth. |

| Output | Type |
|---|---|
| paths | list |

- Codes: 0 ok, 1 failed
- Drivers: files (list)
- Safe: yes
- Id: `skein_steps_data.list_files:list_files`

### read_document

    GIVEN the document data/settings.yaml

Give the mapping in a JSON or YAML file. A file that holds a list is for `read_rows`.

| Parameter | Type | Description |
|---|---|---|
| data | file | The JSON or YAML file that holds one mapping. |

| Output | Type |
|---|---|
| document | dict |

- Codes: 0 ok, 1 failed
- Drivers: files (read)
- Safe: yes
- Id: `skein_steps_data.read_document:read_document`

### read_rows

    GIVEN the rows read from data/tickets.csv

Give every item of a list file. For small files: the outputs are limited to

| Parameter | Type | Description |
|---|---|---|
| data | file | The CSV, TSV, JSON, JSONL or YAML file to read. |

| Output | Type |
|---|---|
| rows | list |

- Codes: 0 ok, 1 failed
- Drivers: files (rows)
- Safe: yes
- Id: `skein_steps_data.read_rows:read_rows`

### write_rows

    THEN {triage.results} are written to triaged.jsonl

Write a list to a file in the work directory; the format follows the extension.

| Parameter | Type | Description |
|---|---|---|
| rows | json | The list to write. Items that are files (the results of an outline whose passes return files) are written as their rows; a failed pass (null) is skipped. |
| name | str | The name of the file to write, with its extension (csv, tsv, json, jsonl, yaml or text). A name, not a path. |

| Output | Type |
|---|---|
| file | File |
| count | int |

- Codes: 0 ok, 1 failed
- Drivers: files (rows, write, writer)
- Safe: yes
- Id: `skein_steps_data.write_rows:write_rows`
