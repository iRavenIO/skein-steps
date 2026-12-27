# Step `index_files`

`GIVEN an index of the files matching {pattern}`

List the files that match a glob, write their sorted paths one per line, and give the index of that list: a list of 100 000 files never enters the context, and an outline over `{<name>.rows}` gets one path per pass.

## Parameters

| Name | Type | Description |
|---|---|---|
| `pattern` | str | A glob, relative to the `root` of the files driver; `**` for any depth. |

## Outputs

| Name | Type |
|---|---|
| `rows` | Rows |
| `count` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `files`: `list`, `write`, `index`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"count": 0, "rows": {"$rows": "files.txt", "count": 0}}
```

## Examples

```skein
GIVEN an index of the files matching data/scans/**/*.png
```

Package `skein-steps-data` · interface 1
