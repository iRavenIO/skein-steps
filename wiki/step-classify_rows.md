# Step `classify_rows`

`WHEN each row of {source:file} is classified by {column} as one of {labels:list} into {name}`

Classify every row of a file with a model and write the rows with a label and a reason.

## Parameters

| Name | Type | Description |
|---|---|---|
| `source` | file | The CSV, TSV or JSONL file whose rows are classified. |
| `column` | str | The column that holds the text to classify. |
| `labels` | list | The labels to choose from, separated by commas. |
| `name` | str | The name of the file to write (`.jsonl` recommended), not a path. |

## Outputs

| Name | Type |
|---|---|
| `output` | File |
| `rows` | int |
| `counts` | dict |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `files`: `rows`, `writer`
- `model`: `structured`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"counts": {}, "output": {"$file": "classified.jsonl"}, "rows": 0}
```

## Examples

```gherkin
WHEN each row of data/tickets.csv is classified by text as one of bug, billing, question into triaged.jsonl
```

Package `skein-steps-ai` · interface 0
