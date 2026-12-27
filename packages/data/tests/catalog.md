# Steps

## Start

### every

    START every {interval:duration}

The flow is meant to run again and again, with this time between two starts.

| Parameter | Type | Description |
|---|---|---|
| interval | duration | the time between two starts, 1 minute or more |

Outputs: none

- Codes: 0 ok, 1 failed
- Drivers: none
- Safe: yes
- Id: `skein.builtin.start:Every`

### every_day

    START every day at {time}

The flow is meant to run once a day, in the time zone of the project.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| time | str | the time of the day, from 00:00 to 23:59 | required\|regex:([01]\d\|2[0-3]):[0-5]\d |

Outputs: none

- Codes: 0 ok, 1 failed
- Drivers: none
- Safe: yes
- Id: `skein.builtin.start:EveryDay`

## Task

### combine_hashes

    THEN the hashes {hashed.results} are combined

Give the SHA-256 of the chunk hashes joined in order. It is a hash of the list of chunk hashes, not the SHA-256 of the file itself: two files with the same chunks have the same combined hash, and a file cut in other chunks has another.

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

Compare an output file with a labelled file. Rows are matched by `key`; every other column that both files have is compared as trimmed lower-case text. Gives the accuracy of each column, and a report of every difference and every key the output lacks.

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

List the files that match a glob, write their sorted paths one per line, and give the index of that list: a list of 100 000 files never enters the context, and an outline over `{<name>.rows}` gets one path per pass.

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

Stream the parts, in order, into one file in the work directory: jsonl and text line by line; csv and tsv with the header of the first part written once (a part with another header fails); json as one array. All parts and the name must have one format.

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

### pick

    WHEN pick {value:json}

Take one value, such as a field of a row, so that routes and later lines can read it.

| Parameter | Type | Description |
|---|---|---|
| value | json |  |

| Output | Type |
|---|---|
| value | any |

- Codes: 0 ok, 1 failed
- Drivers: none
- Safe: yes
- Id: `skein.builtin.pick:Pick`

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

Give every item of a list file. For small files: the outputs are limited to `max_output_bytes`; for large files run an outline over the file.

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

## Otherwise

### the_line_is_done_again

    OTHERWISE the line is done again

After a lost answer the line stays failed in this run, and the next run does it again. The thing may then happen twice. Only under a line with ONCE.

Parameters: none

Outputs: none

- Codes: 0 ok, 1 failed
- Drivers: none
- Safe: yes
- Id: `skein.builtin.otherwise:LineIsDoneAgain`

### the_line_is_skipped

    OTHERWISE the line is skipped

The line counts as skipped, with its failure as the reason, and the flow goes on.

Parameters: none

Outputs: none

- Codes: 0 ok, 1 failed
- Drivers: none
- Safe: yes
- Id: `skein.builtin.otherwise:LineIsSkipped`
