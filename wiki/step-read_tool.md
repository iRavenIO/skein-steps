# Step `read_tool`

`GIVEN the tool {name} is read`

Call a tool that the MCP server marks as read-only; any other tool is refused. The arguments are the doc string of the line, as JSON or YAML, or a table with one row.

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

- `mcp`: `call_read`

Safe: yes

Takes a data table: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the tool get_weather is read
```

Package `skein-steps-mcp` · interface 1
