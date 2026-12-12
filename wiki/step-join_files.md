# Step `join_files`

`THEN the files {parts:files} are joined into {name}`

Stream the parts, in order, into one file in the work directory: jsonl and text line

## Parameters

| Name | Type | Description |
|---|---|---|
| `parts` | files | The files to join, in order: for example the results of an outline whose passes return files. A failed pass (null) is skipped. |
| `name` | str | The name of the file to write, not a path. Its extension is the format of the parts. |

## Outputs

| Name | Type |
|---|---|
| `output` | File |
| `count` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `files`: `rows`, `writer`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"count": 0, "output": {"$file": "joined"}}
```

## Examples

```gherkin
THEN the files {triage.results} are joined into triaged.jsonl
```

Package `skein-steps-data` · interface 0
