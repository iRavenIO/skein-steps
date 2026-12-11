# Step `classify_slice`

`WHEN each row of the part {part:slice} is classified by {column} as one of {labels:list}`

Classify the rows of one part of a large file (a pass of an outline over batches).

## Parameters

| Name | Type | Description |
|---|---|---|
| `part` | slice | The part of the file: the item of an outline with `IN BATCHES OF`. |
| `column` | str | The column that holds the text to classify. |
| `labels` | list | The labels to choose from, separated by commas. |

## Outputs

| Name | Type |
|---|---|
| `output` | File |
| `rows` | int |
| `counts` | dict |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `files`: `slice`, `writer`
- `model`: `structured`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"counts": {}, "output": {"$file": "part.jsonl"}, "rows": 0}
```

## Examples

```gherkin
WHEN each row of the part {part} is classified by text as one of bug, billing, question
```

Package `skein-steps-ai` · interface 0
