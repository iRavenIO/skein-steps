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

### merge_request_merged

    START when a merge request is merged in my-group/my-project

Match a pipeline of GitLab CI for the merge commit of a merge request of the project. The commit must have the message that GitLab writes by itself.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| project | str | The path of the project, such as `my-group/my-project`. Not its number. | required |

| Output | Type |
|---|---|
| iid | int |

- Codes: 0 ok, 1 failed
- Drivers: none
- Safe: yes
- Id: `skein_steps_gitlab.merge_request_merged:merge_request_merged`

### merge_request_opened

    START when a merge request is opened in my-group/my-project

Match a pipeline of GitLab CI for a merge request of the project. GitLab starts one when the merge request is opened and again after each push to it, and does not say which it is.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| project | str | The path of the project, such as `my-group/my-project`. Not its number. | required |

| Output | Type |
|---|---|
| iid | int |

- Codes: 0 ok, 1 failed
- Drivers: none
- Safe: yes
- Id: `skein_steps_gitlab.merge_request_opened:merge_request_opened`

### pipeline_failed

    START when a pipeline fails in my-group/my-project

Match a failed pipeline of the project. GitLab CI has no variable for that, so the job sets `pipeline_status` to `failed` itself and runs with `when: on_failure`.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| project | str | The path of the project, such as `my-group/my-project`. Not its number. | required |

| Output | Type |
|---|---|
| id | int |
| url | str |

- Codes: 0 ok, 1 failed
- Drivers: none
- Safe: yes
- Id: `skein_steps_gitlab.pipeline_failed:pipeline_failed`

### pull_request_merged

    START when a pull request is merged in octo/hello

Match a workflow of GitHub Actions that runs because a pull request of the repository was merged. One that was closed without a merge does not count.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| repo | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

| Output | Type |
|---|---|
| number | int |

- Codes: 0 ok, 1 failed
- Drivers: none
- Safe: yes
- Id: `skein_steps_github.pull_request_merged:pull_request_merged`

### pull_request_opened

    START when a pull request is opened in octo/hello

Match a workflow of GitHub Actions that runs because a pull request of the repository was opened, and not because it was changed.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| repo | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

| Output | Type |
|---|---|
| number | int |

- Codes: 0 ok, 1 failed
- Drivers: none
- Safe: yes
- Id: `skein_steps_github.pull_request_opened:pull_request_opened`

### workflow_run_failed

    START when a workflow run fails in octo/hello

Match a workflow of GitHub Actions that runs because a run of another workflow of the repository failed.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| repo | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

| Output | Type |
|---|---|
| id | int |
| name | str |
| url | str |

- Codes: 0 ok, 1 failed
- Drivers: none
- Safe: yes
- Id: `skein_steps_github.workflow_run_failed:workflow_run_failed`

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

Ask a model about a text file; the instruction is the doc string of the line, and the answer is a file (the way to give or get more than 64 KiB of text).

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

### call_tool

    WHEN the tool save_note is called

Call a tool of an MCP server. It is never repeated, because it may change something. The arguments are the doc string of the line, as JSON or YAML, or a table with one row.

| Parameter | Type | Description |
|---|---|---|
| name | str | The name of the tool, as the server gives it. |

| Output | Type |
|---|---|
| text | str |
| data | dict |
| file | File |
| only_in_file | bool |

- Codes: 0 ok, 1 failed
- Drivers: mcp (call)
- Safe: no
- Takes a data table: yes
- Id: `skein_steps_mcp.call_tool:call_tool`

### classify

    WHEN {ticket.text} is classified as one of bug, billing, question
    WHEN {ticket.text} is classified as one of {config.ticket_labels}

Classify a text as one of a list of labels, with a probability for each label.

| Parameter | Type | Description |
|---|---|---|
| subject | str | The text to classify. |
| labels | any | The labels: a text with commas, a list of texts or of objects with `label`, `description` and `examples`, or a `File` that holds such a list. |

| Output | Type | Rules |
|---|---|---|
| label | str |  |
| reason | str |  |
| probs | dict |  |
| confidence | float | required\|number\|min:0\|max:1 |
| calibrated | bool |  |
| sure | bool |  |

- Codes: 0 ok, 1 failed
- Drivers: decide (decide, optional); model (structured, optional); files (read, optional)
- Safe: yes
- Id: `skein_steps_ai.classify:Classify`

### classify_at

    WHEN {ticket.text} is classified as one of bug, billing, question at 0.7
    WHEN {ticket.text} is classified as one of {config.ticket_labels} at 0.7

Classify a text as one of a list of labels, and say whether the label is sure.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| subject | str | The text to classify. |  |
| labels | any | The labels: a text with commas, a list of texts or of objects with `label`, `description` and `examples`, or a `File` that holds such a list. |  |
| min_confidence | float | The confidence from which the label is sure, from 0 to 1. | required\|number\|min:0\|max:1 |

| Output | Type | Rules |
|---|---|---|
| label | str |  |
| reason | str |  |
| probs | dict |  |
| confidence | float | required\|number\|min:0\|max:1 |
| calibrated | bool |  |
| sure | bool |  |

- Codes: 0 ok, 1 failed
- Drivers: decide (decide, optional); model (structured, optional); files (read, optional)
- Safe: yes
- Id: `skein_steps_ai.classify_at:ClassifyAt`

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

### comment_on_issue

    THEN Fixed in 1.2. is posted as a comment on the issue EX-1

Post a comment on an issue of Jira. It is never repeated, because that would post it twice.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| text | str | The comment, as plain text. |  |
| key | str | The key of the issue, such as `EX-1`. | required |

| Output | Type |
|---|---|
| id | str |

- Codes: 0 ok, 1 failed
- Drivers: jira (add_comment)
- Safe: no
- Id: `skein_steps_jira.comment_on_issue:comment_on_issue`

### comment_on_merge_request

    THEN Thank you. is posted as a comment on the merge request 12 of my-group/my-project

Post a comment on a merge request of GitLab. It is never repeated, because that would post it twice.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| text | str | The comment, in Markdown. |  |
| id | str | The number of the merge request in its project, the 12 of `!12`. | required\|int\|min:1\|convert |
| project | str | The path of the project, such as `my-group/my-project`, or its number. | required |

| Output | Type |
|---|---|
| id | int |

- Codes: 0 ok, 1 failed
- Drivers: gitlab (post_projects_merge_requests_notes)
- Safe: no
- Id: `skein_steps_gitlab.comment_on_merge_request:comment_on_merge_request`

### comment_on_pull_request

    THEN Thank you. is posted as a comment on the pull request 12 of octo/hello

Post a comment on a pull request of GitHub. It is never repeated, because that would post it twice.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| text | str | The comment, in Markdown. |  |
| id | str | The number of the pull request, the 12 of `#12`. | required\|int\|min:1\|convert |
| repo | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

| Output | Type |
|---|---|
| id | int |

- Codes: 0 ok, 1 failed
- Drivers: github (issues_create_comment)
- Safe: no
- Id: `skein_steps_github.comment_on_pull_request:comment_on_pull_request`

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

### delete_address

    WHEN a DELETE is sent to /notes/7

Delete what is at an address of a REST API, without a body. A doc string holds headers, as YAML.

| Parameter | Type | Description |
|---|---|---|
| url | str | A path below the `base_url` of the binding, or a whole address. |

| Output | Type |
|---|---|
| status | int |
| body | str |
| json | any |
| file | File |
| only_in_file | bool |

- Codes: 0 ok, 1 failed
- Drivers: http (delete)
- Safe: yes
- Id: `skein_steps_http.delete_address:delete_address`

### describe_image

    WHEN the image data/photo.jpg is described

Describe an image with a model. The doc string, when there is one, says what to describe; without one the model describes the whole image.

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

### describe_images

    WHEN the images {video.frames} are described

Describe several images together with a model, in one call. The doc string, when there is one, says what to describe. At most 100 images.

| Parameter | Type | Description |
|---|---|---|
| images | json | The images: a list of files, or a file of JSONL with `path` and optional `time_s` on each line. An optional doc string says what to describe. |

| Output | Type | Rules |
|---|---|---|
| text | str | required\|text |

- Codes: 0 ok, 1 failed
- Drivers: model (complete); files (rows)
- Safe: yes
- Id: `skein_steps_ai.describe_images:DescribeImages`

### describe_images_as_schema

    WHEN the images {video.frames} are described as {config.scene_schema}

Describe several images together with a model and answer in the shape of a JSON schema.

| Parameter | Type | Description |
|---|---|---|
| images | json | The images: a list of files, or a file of JSONL with `path` and optional `time_s` on each line. An optional doc string says what to describe. |
| schema | json | The JSON schema of the answer: a `{config.…}` value or a JSON file from another step. |

| Output | Type |
|---|---|
| data | dict |

- Codes: 0 ok, 1 failed
- Drivers: model (structured); files (rows, read)
- Safe: yes
- Id: `skein_steps_ai.describe_images_as_schema:DescribeImagesAsSchema`

### describe_images_as_schema_with_context

    WHEN the images {video.frames} are described as {config.scene_schema} with the context {speech.text}

Describe several images together with a model, with a text that helps to read them, and answer in the shape of a JSON schema.

| Parameter | Type | Description |
|---|---|---|
| images | json | The images: a list of files, or a file of JSONL with `path` and optional `time_s` on each line. An optional doc string says what to describe. |
| schema | json | The JSON schema of the answer: a `{config.…}` value or a JSON file from another step. |
| context | str | Text that helps to read the images, for example a transcript. |

| Output | Type |
|---|---|
| data | dict |

- Codes: 0 ok, 1 failed
- Drivers: model (structured); files (rows, read)
- Safe: yes
- Id: `skein_steps_ai.describe_images_as_schema_with_context:DescribeImagesAsSchemaWithContext`

### describe_images_with_context

    WHEN the images {video.frames} are described with the context {speech.text}

Describe several images together with a model, with a text that helps to read them.

| Parameter | Type | Description |
|---|---|---|
| images | json | The images: a list of files, or a file of JSONL with `path` and optional `time_s` on each line. An optional doc string says what to describe. |
| context | str | Text that helps to read the images, for example a transcript. |

| Output | Type | Rules |
|---|---|---|
| text | str | required\|text |

- Codes: 0 ok, 1 failed
- Drivers: model (complete); files (rows)
- Safe: yes
- Id: `skein_steps_ai.describe_images_with_context:DescribeImagesWithContext`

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

### forecast

    WHEN the next 14 values of {input.sales} are forecast

Forecast the next values of a series with the `forecast` driver. The series has equal steps in time, oldest first. The doc string, when there is one, is the name of the column that holds the numbers in a file or rows. `median` is the 0.5 quantile, `low` the 0.1 quantile and `high` the 0.9 quantile; `file` has one line per step ahead with every quantile.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| horizon | int | How many steps ahead. | required\|int\|min:1 |
| series | json | A reference to the past values: a list of numbers, a CSV or JSONL file (a `File` or its path), or indexed rows. |  |

| Output | Type |
|---|---|
| median | list[float] |
| low | list[float] |
| high | list[float] |
| file | File |
| model | str |

- Codes: 0 ok, 1 failed
- Drivers: forecast (forecast); files (rows, slice, writer)
- Safe: yes
- Id: `skein_steps_ai.forecast:forecast`

### get_response

    GIVEN the response of GET /notes/7

Read an address of a REST API. An answer above 64 KiB, or one that is neither JSON nor text, is only in the file. A doc string holds headers, as YAML.

| Parameter | Type | Description |
|---|---|---|
| url | str | A path below the `base_url` of the binding, or a whole address. |

| Output | Type |
|---|---|
| status | int |
| body | str |
| json | any |
| file | File |
| only_in_file | bool |

- Codes: 0 ok, 1 failed
- Drivers: http (get)
- Safe: yes
- Id: `skein_steps_http.get_response:get_response`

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

Index documents for `retrieve`. The index is a folder of two files; `index` is the file `terms.json` and `passages` the other, which the result cache keeps next to it.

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

### index_vectors

    GIVEN the vectors of data/past.jsonl are indexed in tickets

Index items for `retrieve_similar`: the `model` driver embeds each `text`, and the `vectors` driver keeps the vectors in the SQLite file `db`. The fields other than `id` and `text` are kept as metadata. The file is read in batches of 64 texts; the doc string, when there is one, is another batch size.

| Parameter | Type | Description |
|---|---|---|
| items | file | A JSONL or CSV file of records with `id`, `text` and any other fields. |
| collection | str | The name of the collection: a letter, then letters, digits and _. |

| Output | Type |
|---|---|
| db | File |
| collection | str |
| count | int |

- Codes: 0 ok, 1 failed
- Drivers: model (embed); vectors (upsert); files (rows)
- Safe: yes
- Id: `skein_steps_ai.index_vectors:index_vectors`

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
| issues | list |  |

- Codes: 0 ok, 1 failed, 2 rejected
- Drivers: model (structured)
- Safe: yes
- Id: `skein_steps_ai.judge:Judge`

### judge_with_evidence

    THEN {reply.text} is judged against {passages.file} with the rubric

Judge a value against evidence, a text or a text file, with a rubric (the doc string of the line). Code 2 when it fails.

| Parameter | Type | Description |
|---|---|---|
| answer | str | The value to judge. The rubric is the doc string of the line. |
| evidence | any | What the answer may claim: a text, or a `File` that holds it. |

| Output | Type | Rules |
|---|---|---|
| passed | bool |  |
| score | float | required\|number\|min:0\|max:1 |
| reason | str |  |
| issues | list |  |

- Codes: 0 ok, 1 failed, 2 rejected
- Drivers: model (structured); files (read)
- Safe: yes
- Id: `skein_steps_ai.judge_with_evidence:JudgeWithEvidence`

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

### list_merged_merge_requests

    GIVEN the merge requests of my-group/my-project merged since 2026-12-01

List the merge requests of a project of GitLab that were merged at a time or later, the oldest first: as a file of JSON lines, and as a list without the descriptions.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| project | str | The path of the project, such as `my-group/my-project`, or its number. | required |
| time | str | A date or a time as in ISO 8601, in UTC when it names no zone. |  |

| Output | Type |
|---|---|
| file | File |
| items | list |
| count | int |

- Codes: 0 ok, 1 failed
- Drivers: gitlab (get_projects_merge_requests)
- Safe: yes
- Id: `skein_steps_gitlab.list_merged_merge_requests:list_merged_merge_requests`

### list_merged_pull_requests

    GIVEN the pull requests of octo/hello merged since 2026-12-01

List the pull requests of a repository of GitHub that were merged at a time or later, the oldest first: as a file of JSON lines, and as a list without the descriptions.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| repo | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |
| time | str | A date or a time as in ISO 8601, in UTC when it names no zone. |  |

| Output | Type |
|---|---|
| file | File |
| items | list |
| count | int |

- Codes: 0 ok, 1 failed
- Drivers: github (pulls_list)
- Safe: yes
- Id: `skein_steps_github.list_merged_pull_requests:list_merged_pull_requests`

### list_open_merge_requests

    GIVEN the open merge requests of my-group/my-project

List the open merge requests of a project of GitLab, as a file of JSON lines with the common fields of each.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| project | str | The path of the project, such as `my-group/my-project`, or its number. | required |

| Output | Type |
|---|---|
| file | File |
| count | int |

- Codes: 0 ok, 1 failed
- Drivers: gitlab (get_projects_merge_requests)
- Safe: yes
- Id: `skein_steps_gitlab.list_open_merge_requests:list_open_merge_requests`

### list_open_pull_requests

    GIVEN the open pull requests of octo/hello

List the open pull requests of a repository of GitHub, as a file of JSON lines with the common fields of each.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| repo | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

| Output | Type |
|---|---|
| file | File |
| count | int |

- Codes: 0 ok, 1 failed
- Drivers: github (pulls_list)
- Safe: yes
- Id: `skein_steps_github.list_open_pull_requests:list_open_pull_requests`

### list_tools

    GIVEN the tools of the server

Give every tool of an MCP server as the server describes it, and the names alone.

Parameters: none

| Output | Type |
|---|---|
| tools | list |
| names | list[str] |

- Codes: 0 ok, 1 failed
- Drivers: mcp (tools)
- Safe: yes
- Id: `skein_steps_mcp.list_tools:list_tools`

### move_issue

    THEN the issue EX-1 is moved to Done

Move an issue of Jira to a status, in one transition. An issue that has the status already stays as it is, and `moved` is false.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| key | str | The key of the issue, such as `EX-1`. | required |
| status | str | The name of a status, in capitals or not, such as `Done`. | required |

| Output | Type |
|---|---|
| status | str |
| moved | bool |

- Codes: 0 ok, 1 failed
- Drivers: jira (get_issue, get_transitions, do_transition)
- Safe: no
- Id: `skein_steps_jira.move_issue:move_issue`

### open_github_issue

    THEN the issue The report is empty is opened in octo/hello

Open an issue in a repository of GitHub. The doc string is its description, in Markdown.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| title | str | The title of the issue, one line. | required |
| repo | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

| Output | Type |
|---|---|
| id | int |
| number | int |
| url | str |

- Codes: 0 ok, 1 failed
- Drivers: github (issues_create)
- Key of a bare `ONCE`: `{repo} {title}`
- Safe: no
- Id: `skein_steps_github.open_github_issue:open_github_issue`

### open_gitlab_issue

    THEN the issue The report is empty is opened in my-group/my-project

Open an issue in a project of GitLab. The doc string is its description, in Markdown.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| title | str | The title of the issue, one line. | required |
| project | str | The path of the project, such as `my-group/my-project`, or its number. | required |

| Output | Type |
|---|---|
| id | int |
| iid | int |
| url | str |

- Codes: 0 ok, 1 failed
- Drivers: gitlab (post_projects_issues)
- Key of a bare `ONCE`: `{project} {title}`
- Safe: no
- Id: `skein_steps_gitlab.open_gitlab_issue:open_gitlab_issue`

### open_issue

    THEN the issue The report is empty is opened in EX

Open an issue of the type Task in a project of Jira. The doc string is its description, as plain text.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| summary | str | The title of the issue, one line. | required |
| project | str | The key of the project, such as `EX`. | required |

| Output | Type |
|---|---|
| key | str |
| id | str |

- Codes: 0 ok, 1 failed
- Drivers: jira (create_issue)
- Key of a bare `ONCE`: `{project} {summary}`
- Safe: no
- Id: `skein_steps_jira.open_issue:open_issue`

### open_issue_as

    THEN the issue The report is empty is opened in EX as Bug

Open an issue of a type that the line names in a project of Jira. The doc string is its description, as plain text.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| summary | str | The title of the issue, one line. | required |
| project | str | The key of the project, such as `EX`. | required |
| type | str | A type of issue that the project has, such as `Bug`. | required |

| Output | Type |
|---|---|
| key | str |
| id | str |

- Codes: 0 ok, 1 failed
- Drivers: jira (create_issue)
- Key of a bare `ONCE`: `{project} {summary}`
- Safe: no
- Id: `skein_steps_jira.open_issue_as:open_issue_as`

### open_merge_request

    THEN a merge request from fix-1 is opened in my-group/my-project with title Fix the report

Open a merge request of GitLab into the default branch of the project. The doc string is its description, in Markdown.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| branch | str | The branch with the changes. | required |
| project | str | The path of the project, such as `my-group/my-project`, or its number. | required |
| title | str | The title of the merge request, one line. | required |

| Output | Type |
|---|---|
| id | int |
| iid | int |
| url | str |

- Codes: 0 ok, 1 failed
- Drivers: gitlab (get_projects_by_id, post_projects_merge_requests)
- Key of a bare `ONCE`: `{project} {branch} {title}`
- Safe: no
- Id: `skein_steps_gitlab.open_merge_request:open_merge_request`

### open_merge_request_into

    THEN a merge request from fix-1 into release is opened in my-group/my-project with title Fix the report

Open a merge request of GitLab into a branch that the line names. The doc string is its description, in Markdown.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| branch | str | The branch with the changes. | required |
| target | str | The branch that gets the changes. | required |
| project | str | The path of the project, such as `my-group/my-project`, or its number. | required |
| title | str | The title of the merge request, one line. | required |

| Output | Type |
|---|---|
| id | int |
| iid | int |
| url | str |

- Codes: 0 ok, 1 failed
- Drivers: gitlab (post_projects_merge_requests)
- Key of a bare `ONCE`: `{project} {branch} {title}`
- Safe: no
- Id: `skein_steps_gitlab.open_merge_request_into:open_merge_request_into`

### open_pull_request

    THEN a pull request from fix-1 is opened in octo/hello with title Fix the report

Open a pull request of GitHub into the default branch of the repository. The doc string is its description, in Markdown.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| branch | str | The branch with the changes. From a fork: `owner:branch`. | required |
| repo | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |
| title | str | The title of the pull request, one line. | required |

| Output | Type |
|---|---|
| id | int |
| number | int |
| url | str |

- Codes: 0 ok, 1 failed
- Drivers: github (repos_get, pulls_create)
- Key of a bare `ONCE`: `{repo} {branch} {title}`
- Safe: no
- Id: `skein_steps_github.open_pull_request:open_pull_request`

### open_pull_request_into

    THEN a pull request from fix-1 into release is opened in octo/hello with title Fix the report

Open a pull request of GitHub into a branch that the line names. The doc string is its description, in Markdown.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| branch | str | The branch with the changes. From a fork: `owner:branch`. | required |
| target | str | The branch that gets the changes. | required |
| repo | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |
| title | str | The title of the pull request, one line. | required |

| Output | Type |
|---|---|
| id | int |
| number | int |
| url | str |

- Codes: 0 ok, 1 failed
- Drivers: github (pulls_create)
- Key of a bare `ONCE`: `{repo} {branch} {title}`
- Safe: no
- Id: `skein_steps_github.open_pull_request_into:open_pull_request_into`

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

### post_message

    THEN The report is ready. is posted to the channel {config.channel}

Post a message to a channel of Slack. It is never repeated, because that would post it twice.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| text | str | The message, in Slack's own markup. `&`, `<` and `>` are shown as they are. | required |
| channel | str | The id of a channel, such as `C123ABC456`, or of a user. | required |

| Output | Type |
|---|---|
| ts | str |
| channel | str |
| message | dict |

- Codes: 0 ok, 1 failed
- Drivers: slack (chat_post_message)
- Safe: no
- Id: `skein_steps_slack.post_message:post_message`

### read_comments

    GIVEN the comments of the issue EX-1

Read the comments of an issue of Jira, as a file of JSON lines, the oldest first.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| key | str | The key of the issue, such as `EX-1`. | required |

| Output | Type |
|---|---|
| file | File |
| count | int |

- Codes: 0 ok, 1 failed
- Drivers: jira (get_comments)
- Safe: yes
- Id: `skein_steps_jira.read_comments:read_comments`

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

### read_github_file

    GIVEN the file docs/index.md of octo/hello at main

Read a file from a repository of GitHub, byte for byte.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| path | str | The path of the file in the repository. | required |
| repo | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |
| ref | str | A branch, a tag or a commit. | required |

| Output | Type |
|---|---|
| file | File |

- Codes: 0 ok, 1 failed
- Drivers: github (repos_get_content, git_get_blob)
- Safe: yes
- Id: `skein_steps_github.read_github_file:read_github_file`

### read_gitlab_file

    GIVEN the file docs/index.md of my-group/my-project at main

Read a file from a repository of GitLab, byte for byte.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| path | str | The path of the file in the repository. | required |
| project | str | The path of the project, such as `my-group/my-project`, or its number. | required |
| ref | str | A branch, a tag or a commit. | required |

| Output | Type |
|---|---|
| file | File |

- Codes: 0 ok, 1 failed
- Drivers: gitlab (get_projects_repository_files_by_file_path)
- Safe: yes
- Id: `skein_steps_gitlab.read_gitlab_file:read_gitlab_file`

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

### read_issue

    GIVEN the issue EX-1

Read an issue of Jira: its common fields as plain values, and everything that Jira gives as a file.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| key | str | The key of the issue, such as `EX-1`. | required |

| Output | Type |
|---|---|
| key | str |
| summary | str |
| description | str |
| status | str |
| type | str |
| labels | list[str] |
| assignee | str |
| file | File |

- Codes: 0 ok, 1 failed
- Drivers: jira (get_issue)
- Safe: yes
- Id: `skein_steps_jira.read_issue:read_issue`

### read_merge_request

    GIVEN the merge request 12 of my-group/my-project

Read a merge request of GitLab: its common fields as plain values, and everything that GitLab gives as a file.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| id | str | The number of the merge request in its project, the 12 of `!12`. | required\|int\|min:1\|convert |
| project | str | The path of the project, such as `my-group/my-project`, or its number. | required |

| Output | Type |
|---|---|
| id | int |
| iid | int |
| title | str |
| description | str |
| state | str |
| draft | bool |
| author | str |
| source_branch | str |
| target_branch | str |
| labels | list[str] |
| sha | str |
| merged_at | str |
| url | str |
| file | File |

- Codes: 0 ok, 1 failed
- Drivers: gitlab (get_projects_merge_requests_by_merge_request_iid)
- Safe: yes
- Id: `skein_steps_gitlab.read_merge_request:read_merge_request`

### read_merge_request_diff

    GIVEN the diff of the merge request 12 of my-group/my-project

Read the changes of a merge request of GitLab, as a file in the form of `git diff`. `left_out` names the files whose changes GitLab does not give, because they are too large.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| id | str | The number of the merge request in its project, the 12 of `!12`. | required\|int\|min:1\|convert |
| project | str | The path of the project, such as `my-group/my-project`, or its number. | required |

| Output | Type |
|---|---|
| file | File |
| count | int |
| left_out | list[str] |

- Codes: 0 ok, 1 failed
- Drivers: gitlab (get_projects_merge_requests_diffs)
- Safe: yes
- Id: `skein_steps_gitlab.read_merge_request_diff:read_merge_request_diff`

### read_merge_request_pipeline

    GIVEN the pipeline of the merge request 12 of my-group/my-project

Read the newest pipeline of a merge request of GitLab. Without one the status is `none`, and `passed` is false.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| id | str | The number of the merge request in its project, the 12 of `!12`. | required\|int\|min:1\|convert |
| project | str | The path of the project, such as `my-group/my-project`, or its number. | required |

| Output | Type |
|---|---|
| id | int |
| status | str |
| passed | bool |
| url | str |

- Codes: 0 ok, 1 failed
- Drivers: gitlab (get_projects_merge_requests_pipelines)
- Safe: yes
- Id: `skein_steps_gitlab.read_merge_request_pipeline:read_merge_request_pipeline`

### read_messages

    GIVEN the messages of the channel {config.channel} since 2026-12-01

Read the messages of a channel after a time, as a file of JSON lines, the oldest first. The replies in a thread are not among them.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| channel | str | The id of a channel, such as `C123ABC456`, or of a user. | required |
| time | str | A date or a time as in ISO 8601, in UTC when it names no zone, or the `ts` of a message. |  |

| Output | Type |
|---|---|
| file | File |
| count | int |

- Codes: 0 ok, 1 failed
- Drivers: slack (conversations_history)
- Safe: yes
- Id: `skein_steps_slack.read_messages:read_messages`

### read_pull_request

    GIVEN the pull request 12 of octo/hello

Read a pull request of GitHub: its common fields as plain values, and everything that GitHub gives as a file.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| id | str | The number of the pull request, the 12 of `#12`. | required\|int\|min:1\|convert |
| repo | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

| Output | Type |
|---|---|
| id | int |
| number | int |
| title | str |
| description | str |
| state | str |
| draft | bool |
| author | str |
| source_branch | str |
| target_branch | str |
| labels | list[str] |
| sha | str |
| merged_at | str |
| url | str |
| file | File |

- Codes: 0 ok, 1 failed
- Drivers: github (pulls_get)
- Safe: yes
- Id: `skein_steps_github.read_pull_request:read_pull_request`

### read_pull_request_checks

    GIVEN the checks of the pull request 12 of octo/hello

Read the checks of the last commit of a pull request of GitHub. `status` is `failure`, `pending`, `success`, or `none` without checks; `passed` is true only for `success`.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| id | str | The number of the pull request, the 12 of `#12`. | required\|int\|min:1\|convert |
| repo | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

| Output | Type |
|---|---|
| status | str |
| passed | bool |
| failed | list[str] |
| file | File |
| count | int |

- Codes: 0 ok, 1 failed
- Drivers: github (pulls_get, checks_list_for_ref)
- Safe: yes
- Id: `skein_steps_github.read_pull_request_checks:read_pull_request_checks`

### read_pull_request_diff

    GIVEN the diff of the pull request 12 of octo/hello

Read the changes of a pull request of GitHub, as a file in the form of `git diff`. `left_out` names the files whose changes GitHub does not give: too large, or not a text.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| id | str | The number of the pull request, the 12 of `#12`. | required\|int\|min:1\|convert |
| repo | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

| Output | Type |
|---|---|
| file | File |
| count | int |
| left_out | list[str] |

- Codes: 0 ok, 1 failed
- Drivers: github (pulls_list_files)
- Safe: yes
- Id: `skein_steps_github.read_pull_request_diff:read_pull_request_diff`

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

### read_tool

    GIVEN the tool get_weather is read

Call a tool that the MCP server marks as read-only; any other tool is refused. The arguments are the doc string of the line, as JSON or YAML, or a table with one row.

| Parameter | Type | Description |
|---|---|---|
| name | str | The name of the tool, as the server gives it. |

| Output | Type |
|---|---|
| text | str |
| data | dict |
| file | File |
| only_in_file | bool |

- Codes: 0 ok, 1 failed
- Drivers: mcp (call_read)
- Safe: yes
- Takes a data table: yes
- Id: `skein_steps_mcp.read_tool:read_tool`

### reply_to_message

    THEN It is solved. is posted as a reply to {posted.message}

Post a reply in the thread of a message. A reply to a reply goes to the same thread. It is never repeated, because that would post it twice.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| text | str | The message, in Slack's own markup. `&`, `<` and `>` are shown as they are. | required |
| message | json | The output `message` of a line that posted, or a row of `read_messages`. |  |

| Output | Type |
|---|---|
| ts | str |
| channel | str |
| message | dict |

- Codes: 0 ok, 1 failed
- Drivers: slack (chat_post_message)
- Safe: no
- Id: `skein_steps_slack.reply_to_message:reply_to_message`

### retrieve

    GIVEN the 3 passages about {ticket.text} from {docs.index}

Find the passages of the indexed documents that best match a text. They are written to `passages.md`, each as `<passage source="…">…</passage>`, best first; `sources` lists their documents in order and `best` is the source of the first (empty when nothing matched).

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

### retrieve_similar

    GIVEN the 3 items most like {ticket.text} from {past.db} in {past.collection}

Find the items whose meaning is nearest to a text. `file` has one line per item with `id`, `distance` and `metadata`, the nearest first; `ids` lists them and `best` is the first (empty when nothing matched). The doc string, when there is one, is a JSON object: only items whose metadata has these values are kept. The search can be approximate (vec1).

| Parameter | Type | Description | Rules |
|---|---|---|---|
| k | int | How many items (1 to 1000). | required\|int\|min:1\|max:1000 |
| query | str | The text to compare with. |  |
| db | file | The `db` of `index_vectors`. |  |
| collection | str | The `collection` of `index_vectors`. |  |

| Output | Type |
|---|---|
| file | File |
| ids | list[str] |
| best | str |

- Codes: 0 ok, 1 failed
- Drivers: model (embed); vectors (query); files (writer)
- Safe: yes
- Id: `skein_steps_ai.retrieve_similar:retrieve_similar`

### retrieve_under

    GIVEN the 3 passages about {ticket.text} under docs/{ticket.team}/ from {d.index}

Find the passages that best match a text, as `retrieve` does, among the documents whose path starts with `under`. When there are none, `file` is empty and `best` is empty.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| k | int | How many passages (1 to 50). | required\|int\|min:1\|max:50 |
| text | str | What to look for: a question or a few words. |  |
| under | str | The start of the path of a document, such as `docs/billing/`, or several with commas. |  |
| index | file | The `index` of `index_documents`. |  |

| Output | Type | Rules |
|---|---|---|
| file | File |  |
| sources | list[str] |  |
| best | str | text |

- Codes: 0 ok, 1 failed
- Drivers: search (query); files (write)
- Safe: yes
- Id: `skein_steps_ai.retrieve_under:retrieve_under`

### screen_text

    WHEN {ticket.text} is screened for instructions

Check a text for orders to an AI model with rules: known phrases, hidden characters and hidden markup. No model is asked.

| Parameter | Type | Description |
|---|---|---|
| subject | str | The text from outside, before it goes into a prompt. |

| Output | Type | Rules |
|---|---|---|
| flagged | bool |  |
| reasons | list |  |
| confidence | float | number\|min:0\|max:1 |
| layer | str |  |

- Codes: 0 ok, 1 failed
- Drivers: files (read, optional)
- Safe: yes
- Takes a data table: yes
- Id: `skein_steps_ai.screen_text:ScreenText`

### screen_text_at

    WHEN {ticket.text} is screened for instructions at 0.7

Check a text for orders to an AI model with rules, as `screen_text`, and ask a model when the rules find nothing.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| subject | str | The text from outside, before it goes into a prompt. |  |
| min_confidence | float | The confidence from which the text is flagged, from 0 to 1. | required\|number\|min:0\|max:1 |

| Output | Type | Rules |
|---|---|---|
| flagged | bool |  |
| reasons | list |  |
| confidence | float | number\|min:0\|max:1 |
| layer | str |  |

- Codes: 0 ok, 1 failed
- Drivers: decide (decide, optional); model (structured, optional); files (read, optional)
- Safe: yes
- Takes a data table: yes
- Id: `skein_steps_ai.screen_text_at:ScreenTextAt`

### search_github_issues

    GIVEN the issues of octo/hello matching empty report is:open

Find the issues of a repository of GitHub, as a file of JSON lines with the common fields of each. `complete` is false when GitHub did not give all of them.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| repo | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |
| query | str | Words, and the terms of GitHub's search such as `is:open`. | required |

| Output | Type |
|---|---|
| file | File |
| count | int |
| complete | bool |

- Codes: 0 ok, 1 failed
- Drivers: github (search_issues_and_pull_requests)
- Safe: yes
- Id: `skein_steps_github.search_github_issues:search_github_issues`

### search_gitlab_issues

    GIVEN the issues of my-group/my-project matching empty report

Find the issues of a project of GitLab by words, open and closed ones, as a file of JSON lines with the common fields of each.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| project | str | The path of the project, such as `my-group/my-project`, or its number. | required |
| query | str | Words that the title or the description has. | required |

| Output | Type |
|---|---|
| file | File |
| count | int |

- Codes: 0 ok, 1 failed
- Drivers: gitlab (get_projects_issues)
- Safe: yes
- Id: `skein_steps_gitlab.search_gitlab_issues:search_gitlab_issues`

### search_issues

    GIVEN the issues matching project = EX AND status = Done

Find the issues of Jira that match a search, as a file of JSON lines with the common fields of each.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| jql | str | A search in Jira's query language, JQL. | required |

| Output | Type |
|---|---|
| file | File |
| count | int |

- Codes: 0 ok, 1 failed
- Drivers: jira (search_and_reconsile_issues_using_jql)
- Safe: yes
- Id: `skein_steps_jira.search_issues:search_issues`

### send_delete

    WHEN {input.filter} is sent with DELETE to /notes

Delete at an address of a REST API that takes a body with DELETE. Without a body, the line is `WHEN a DELETE is sent to {url}`. A doc string holds headers, as YAML.

| Parameter | Type | Description |
|---|---|---|
| body | any | What to send, as JSON: a value such as `{input.note}`, or a text. A text is sent as a JSON text, also when it looks like JSON. A file cannot be sent. |
| url | str | A path below the `base_url` of the binding, or a whole address. |

| Output | Type |
|---|---|
| status | int |
| body | str |
| json | any |
| file | File |
| only_in_file | bool |

- Codes: 0 ok, 1 failed
- Drivers: http (delete)
- Safe: yes
- Id: `skein_steps_http.send_delete:send_delete`

### send_email

    THEN the email {answer.text} is sent to {ticket.email} with subject Your question

Send a message to one address. The id is the one the mail server took, not a proof that the message arrived.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| body | str | The text of the message. |  |
| to | str | One address: `ann@example.com` or `Ann Lee <ann@example.com>`. | required |
| subject | str | The subject, one line. | required |

| Output | Type |
|---|---|
| id | str |

- Codes: 0 ok, 1 failed
- Drivers: email (send)
- Key of a bare `ONCE`: `{to} {subject}`
- Safe: no
- Id: `skein_steps_email.send_email:send_email`

### send_email_text

    THEN the email is sent to {ticket.email} with subject We got your question

Send the doc string of the line as a message to one address.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| to | str | One address: `ann@example.com` or `Ann Lee <ann@example.com>`. | required |
| subject | str | The subject, one line. | required |

| Output | Type |
|---|---|
| id | str |

- Codes: 0 ok, 1 failed
- Drivers: email (send)
- Key of a bare `ONCE`: `{to} {subject}`
- Safe: no
- Id: `skein_steps_email.send_email_text:send_email_text`

### send_email_text_with_files

    THEN the email is sent to {config.boss} with subject Report with the files out/*.pdf

Send the doc string of the line as a message, with files, to one address.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| to | str | One address: `ann@example.com` or `Ann Lee <ann@example.com>`. | required |
| subject | str | The subject, one line. | required |
| files | files | The files to attach: a glob, or a list of files. |  |

| Output | Type |
|---|---|
| id | str |

- Codes: 0 ok, 1 failed
- Drivers: email (send)
- Key of a bare `ONCE`: `{to} {subject}`
- Safe: no
- Id: `skein_steps_email.send_email_text_with_files:send_email_text_with_files`

### send_email_with_files

    THEN the email {note.text} is sent to {config.boss} with subject The report with the files out/*.pdf

Send a message with files to one address.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| body | str | The text of the message. |  |
| to | str | One address: `ann@example.com` or `Ann Lee <ann@example.com>`. | required |
| subject | str | The subject, one line. | required |
| files | files | The files to attach: a glob, or a list of files. |  |

| Output | Type |
|---|---|
| id | str |

- Codes: 0 ok, 1 failed
- Drivers: email (send)
- Key of a bare `ONCE`: `{to} {subject}`
- Safe: no
- Id: `skein_steps_email.send_email_with_files:send_email_with_files`

### send_patch

    WHEN {input.change} is sent with PATCH to /notes/7

Change a part of what is at an address of a REST API. It is never repeated, because sending it twice can do the thing twice. A doc string holds headers, as YAML.

| Parameter | Type | Description |
|---|---|---|
| body | any | What to send, as JSON: a value such as `{input.note}`, or a text. A text is sent as a JSON text, also when it looks like JSON. A file cannot be sent. |
| url | str | A path below the `base_url` of the binding, or a whole address. |

| Output | Type |
|---|---|
| status | int |
| body | str |
| json | any |
| file | File |
| only_in_file | bool |

- Codes: 0 ok, 1 failed
- Drivers: http (patch)
- Safe: no
- Id: `skein_steps_http.send_patch:send_patch`

### send_post

    WHEN {input.note} is sent with POST to /notes

Send a value to an address of a REST API with POST. It is never repeated, because sending it twice can do the thing twice. A doc string holds headers, as YAML.

| Parameter | Type | Description |
|---|---|---|
| body | any | What to send, as JSON: a value such as `{input.note}`, or a text. A text is sent as a JSON text, also when it looks like JSON. A file cannot be sent. |
| url | str | A path below the `base_url` of the binding, or a whole address. |

| Output | Type |
|---|---|
| status | int |
| body | str |
| json | any |
| file | File |
| only_in_file | bool |

- Codes: 0 ok, 1 failed
- Drivers: http (post)
- Safe: no
- Id: `skein_steps_http.send_post:send_post`

### send_put

    WHEN {input.note} is sent with PUT to /notes/7

Put a value at an address of a REST API, in place of what is there. A doc string holds headers, as YAML.

| Parameter | Type | Description |
|---|---|---|
| body | any | What to send, as JSON: a value such as `{input.note}`, or a text. A text is sent as a JSON text, also when it looks like JSON. A file cannot be sent. |
| url | str | A path below the `base_url` of the binding, or a whole address. |

| Output | Type |
|---|---|
| status | int |
| body | str |
| json | any |
| file | File |
| only_in_file | bool |

- Codes: 0 ok, 1 failed
- Drivers: http (put)
- Safe: yes
- Id: `skein_steps_http.send_put:send_put`

### speak

    WHEN {answer.text} is spoken into answer.mp3

Say a text with the `speech` driver and write the audio to a file of the work directory. The extension of the name is the audio format; the voice is the binding's `voice` setting.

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

Transcribe a recording with the `speech` driver. The whole text goes to a file; `text` holds it too when it fits in 64 KiB. The doc string, when there is one, is context for the provider (names, terms). Of a video (mp4, mov, mkv, webm) the audio track is taken out with `ffmpeg` first.

| Parameter | Type | Description |
|---|---|---|
| audio | file | The recording; the formats depend on the provider (mp3, wav, m4a, ogg, flac). Or a video (mp4, mov, mkv, webm). |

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

### transcribe_with_timings

    WHEN the audio data/demo.mp4 is transcribed with timings

Transcribe a recording or a video and give the time of each part.

| Parameter | Type | Description |
|---|---|---|
| audio | file | The recording; the formats depend on the provider (mp3, wav, m4a, ogg, flac). Or a video (mp4, mov, mkv, webm). |

| Output | Type | Rules |
|---|---|---|
| transcript | File |  |
| text | str | text\|max:65536 |
| characters | int | int\|min:0 |
| language | str |  |
| duration_s | float | number\|min:0 |
| segments | File |  |

- Codes: 0 ok, 1 failed
- Drivers: speech (transcribe); files (write)
- Safe: yes
- Id: `skein_steps_ai.transcribe_with_timings:TranscribeWithTimings`

### upload_file

    THEN the file out/report.pdf is uploaded to the channel {config.channel}

Upload a file to Slack and show it in a channel. It is never repeated, because that would show it twice.

| Parameter | Type | Description | Rules |
|---|---|---|---|
| file | file | The file. It keeps its name. |  |
| channel | str | The id of a channel, such as `C123ABC456`, or of a user. | required |

| Output | Type |
|---|---|
| id | str |

- Codes: 0 ok, 1 failed
- Drivers: slack (files_upload)
- Safe: no
- Id: `skein_steps_slack.upload_file:upload_file`

### video_frames

    GIVEN the frames of data/demo.mp4 every 5 seconds

Take a frame of a video every few seconds, and its audio track, with `ffmpeg`.

| Parameter | Type | Description |
|---|---|---|
| video | file | The video: a local file that ffmpeg can read (mp4, mov, mkv, webm). |
| seconds | float | The time between two frames. |

| Output | Type | Rules |
|---|---|---|
| frames | File |  |
| count | int | int\|min:0 |
| audio | list[File] |  |
| duration_s | float | number\|min:0 |

- Codes: 0 ok, 1 failed
- Drivers: none
- Safe: yes
- Takes a data table: yes
- Id: `skein_steps_ai.video_frames:VideoFrames`

### video_frames_at_scene_changes

    GIVEN the frames of data/demo.mp4 at scene changes

Take a frame of a video at its start and at each scene change, and its audio track, with `ffmpeg`.

| Parameter | Type | Description |
|---|---|---|
| video | file | The video: a local file that ffmpeg can read (mp4, mov, mkv, webm). |

| Output | Type | Rules |
|---|---|---|
| frames | File |  |
| count | int | int\|min:0 |
| audio | list[File] |  |
| duration_s | float | number\|min:0 |

- Codes: 0 ok, 1 failed
- Drivers: none
- Safe: yes
- Takes a data table: yes
- Id: `skein_steps_ai.video_frames_at_scene_changes:VideoFramesAtSceneChanges`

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
