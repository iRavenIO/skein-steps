# Step `ask_file`

`WHEN the model is shown {document:file}`

Ask a model about a text file; the instruction is the doc string of the line, and the answer is a file (the way to give or get more than 64 KiB of text).

## Parameters

| Name | Type | Description |
|---|---|---|
| `document` | file | The text file to give to the model. The instruction is the doc string. |

## Outputs

| Name | Type |
|---|---|
| `answer` | File |
| `characters` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `files`: `read`, `write`
- `model`: `complete`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"answer": {"$file": "answer.md"}, "characters": 0}
```

## Examples

```skein
WHEN the model is shown data/report.md
```

Package `skein-steps-ai` · interface 1
