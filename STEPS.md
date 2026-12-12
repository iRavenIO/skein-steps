# Steps

## Task

### ask

    WHEN the model is asked What is a good name for a cat?

Ask a model a question and give its answer as text (up to 64 KiB).

| Parameter | Type | Description |
|---|---|---|
| prompt | str | The question or instruction for the model. |

| Output | Type |
|---|---|
| answer | str |

- Codes: 0 ok, 1 failed
- Drivers: model (complete)
- Safe: yes
- Id: `skein_steps_ai.ask:Ask`

### ask_file

    WHEN the model is shown data/report.md

Ask a model about a text file; the instruction is the doc string of the line, and the

| Parameter | Type | Description |
|---|---|---|
| document | file | The text file to give to the model. The instruction is the doc string. |

| Output | Type |
|---|---|
| answer | File |
| characters | int |

- Codes: 0 ok, 1 failed
- Drivers: files (read, write); model (complete)
- Safe: yes
- Id: `skein_steps_ai.ask_file:AskFile`

### classify

    WHEN {ticket.text} is classified as one of bug, billing, question

Classify a text as one of a list of labels with a model.

| Parameter | Type | Description |
|---|---|---|
| text | str | The text to classify. |
| labels | list | The labels to choose from, separated by commas. |

| Output | Type |
|---|---|
| label | str |
| reason | str |

- Codes: 0 ok, 1 failed
- Drivers: model (structured)
- Safe: yes
- Id: `skein_steps_ai.classify:Classify`

### classify_rows

    WHEN each row of data/tickets.csv is classified by text as one of bug, billing, question into triaged.jsonl

Classify every row of a file with a model and write the rows with a label and a reason.

| Parameter | Type | Description |
|---|---|---|
| source | file | The CSV, TSV or JSONL file whose rows are classified. |
| column | str | The column that holds the text to classify. |
| labels | list | The labels to choose from, separated by commas. |
| name | str | The name of the file to write (`.jsonl` recommended), not a path. |

| Output | Type |
|---|---|
| output | File |
| rows | int |
| counts | dict |

- Codes: 0 ok, 1 failed
- Drivers: files (rows, writer); model (structured)
- Safe: yes
- Id: `skein_steps_ai.classify_rows:ClassifyRows`

### classify_slice

    WHEN each row of the part {part} is classified by text as one of bug, billing, question

Classify the rows of one part of a large file (a pass of an outline over batches).

| Parameter | Type | Description |
|---|---|---|
| part | slice | The part of the file: the item of an outline with `IN BATCHES OF`. |
| column | str | The column that holds the text to classify. |
| labels | list | The labels to choose from, separated by commas. |

| Output | Type |
|---|---|
| output | File |
| rows | int |
| counts | dict |

- Codes: 0 ok, 1 failed
- Drivers: files (slice, writer); model (structured)
- Safe: yes
- Id: `skein_steps_ai.classify_slice:ClassifySlice`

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

### describe_image

    WHEN the image data/photo.jpg is described

Describe an image with a model. The doc string, when there is one, says what to

| Parameter | Type | Description |
|---|---|---|
| image | file | The image: JPEG, PNG, GIF or WebP. An optional doc string says what to describe. |

| Output | Type | Rules |
|---|---|---|
| description | str | required\|text |

- Codes: 0 ok, 1 failed
- Drivers: model (complete)
- Safe: yes
- Id: `skein_steps_ai.describe_image:DescribeImage`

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

### extract

    WHEN name, date are extracted from {mail.body}

Extract named values from a text with a model.

| Parameter | Type | Description |
|---|---|---|
| fields | list | The names of the values to extract, separated by commas. |
| text | str | The text to read. |

| Output | Type |
|---|---|
| data | dict |

- Codes: 0 ok, 1 failed
- Drivers: model (structured)
- Safe: yes
- Id: `skein_steps_ai.extract:Extract`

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

### index_documents

    GIVEN the documents {found.paths}

Index documents for `retrieve`. The index is a folder of two files; `index` is the file

| Parameter | Type | Description |
|---|---|---|
| docs | files | The documents to index: a list of files (Markdown or text). |

| Output | Type |
|---|---|
| index | File |
| passages | File |
| documents | int |

- Codes: 0 ok, 1 failed
- Drivers: search (build)
- Safe: yes
- Id: `skein_steps_ai.index_documents:index_documents`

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

### judge

    THEN {fix.patch} is judged with the rubric

Judge a value with a rubric (the doc string of the line). Code 2 when it fails.

| Parameter | Type | Description |
|---|---|---|
| answer | str | The value to judge. The rubric is the doc string of the line. |

| Output | Type | Rules |
|---|---|---|
| passed | bool |  |
| score | float | required\|number\|min:0\|max:1 |
| reason | str |  |

- Codes: 0 ok, 1 failed, 2 rejected
- Drivers: model (structured)
- Safe: yes
- Id: `skein_steps_ai.judge:Judge`

### label_image

    WHEN the image data/photo.jpg is labelled as one of damaged, intact

Label an image as one of a list of labels with a model.

| Parameter | Type | Description |
|---|---|---|
| image | file | The image: JPEG, PNG, GIF or WebP. |
| labels | list | The labels to choose from, separated by commas. |

| Output | Type | Rules |
|---|---|---|
| label | str | required\|text |
| reason | str |  |

- Codes: 0 ok, 1 failed
- Drivers: model (structured)
- Safe: yes
- Id: `skein_steps_ai.label_image:LabelImage`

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

### read_image

    WHEN total, date are read from the image data/receipt.jpg

Read named values from an image with a model.

| Parameter | Type | Description |
|---|---|---|
| fields | list | The names of the values to read, separated by commas. |
| image | file | The image: JPEG, PNG, GIF or WebP. |

| Output | Type |
|---|---|
| data | dict |

- Codes: 0 ok, 1 failed
- Drivers: model (structured)
- Safe: yes
- Id: `skein_steps_ai.read_image:ReadImage`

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

### retrieve

    GIVEN the 3 passages about {ticket.text} from {docs.index}

Find the passages of the indexed documents that best match a text. They are written to

| Parameter | Type | Description | Rules |
|---|---|---|---|
| k | int | How many passages (1 to 50). | required\|int\|min:1\|max:50 |
| text | str | What to look for: a question or a few words. |  |
| index | file | The `index` of `index_documents`. |  |

| Output | Type | Rules |
|---|---|---|
| file | File |  |
| sources | list[str] |  |
| best | str | text |

- Codes: 0 ok, 1 failed
- Drivers: search (query); files (write)
- Safe: yes
- Id: `skein_steps_ai.retrieve:retrieve`

### speak

    WHEN {answer.text} is spoken into answer.mp3

Say a text with the `speech` driver and write the audio to a file of the work

| Parameter | Type | Description |
|---|---|---|
| text | str | The text to say. |
| name | str | The audio file name with its extension (mp3, wav, ...). A name, not a path. |

| Output | Type | Rules |
|---|---|---|
| audio | File |  |
| bytes | int | int\|min:0 |

- Codes: 0 ok, 1 failed
- Drivers: speech (speak)
- Safe: yes
- Id: `skein_steps_ai.speak:Speak`

### transcribe

    WHEN the audio data/call.mp3 is transcribed

Transcribe a recording with the `speech` driver. The whole text goes to a file; `text`

| Parameter | Type | Description |
|---|---|---|
| audio | file | The recording; the formats depend on the provider (mp3, wav, m4a, ogg, flac). |

| Output | Type | Rules |
|---|---|---|
| transcript | File |  |
| text | str | text\|max:65536 |
| characters | int | int\|min:0 |
| language | str |  |
| duration_s | float | number\|min:0 |

- Codes: 0 ok, 1 failed
- Drivers: speech (transcribe); files (write)
- Safe: yes
- Id: `skein_steps_ai.transcribe:Transcribe`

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
