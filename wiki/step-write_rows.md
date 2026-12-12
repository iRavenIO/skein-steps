# Step `write_rows`

`THEN {rows:json} are written to {name}`

Write a list to a file in the work directory; the format follows the extension.

## Parameters

| Name | Type | Description |
|---|---|---|
| `rows` | json | The list to write. Items that are files (the results of an outline whose passes return files) are written as their rows; a failed pass (null) is skipped. |
| `name` | str | The name of the file to write, with its extension (csv, tsv, json, jsonl, yaml or text). A name, not a path. |

## Outputs

| Name | Type |
|---|---|
| `file` | File |
| `count` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `files`: `rows`, `write`, `writer`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"count": 0, "file": {"$file": "dry-run"}}
```

## Examples

```gherkin
THEN {triage.results} are written to triaged.jsonl
```

Package `skein-steps-data` · interface 0
