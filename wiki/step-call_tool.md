# Step `call_tool`

`WHEN the tool {name} is called`

Call a tool of an MCP server. It is never repeated, because it may change something. The arguments are the doc string of the line, as JSON or YAML, or a table with one row.

## Parameters

| Name | Type | Description |
|---|---|---|
| `name` | str | The name of the tool, as the server gives it. |

## Outputs

| Name | Type |
|---|---|
| `text` | str |
| `data` | dict |
| `file` | File |
| `only_in_file` | bool |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `mcp`: `call`

Safe: no

Takes a data table: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"data": {}, "file": {"$file": "result.json"}, "only_in_file": false, "text": ""}
```

## Examples

```skein
WHEN the tool save_note is called
```

Package `skein-steps-mcp` · interface 1
