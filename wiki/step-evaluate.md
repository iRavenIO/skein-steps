# Step `evaluate`

`THEN {output:file} is compared with {expected:file} by {key}`

Compare an output file with a labelled file. Rows are matched by `key`; every other column that both files have is compared as trimmed lower-case text. Gives the accuracy of each column, and a report of every difference and every key the output lacks.

## Parameters

| Name | Type | Description |
|---|---|---|
| `output` | file | The file to check: CSV, TSV or JSONL. |
| `expected` | file | The labelled file, with the right values. |
| `key` | str | The column that matches a row of one file with a row of the other. |

## Outputs

| Name | Type |
|---|---|
| `accuracy` | dict |
| `rows` | int |
| `missing` | int |
| `report` | File |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `files`: `rows`, `writer`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"accuracy": {}, "missing": 0, "report": {"$file": "evaluation.jsonl"}, "rows": 0}
```

## Examples

```skein
THEN {triage.output} is compared with data/labels.csv by id
```

Package `skein-steps-data` · interface 1
