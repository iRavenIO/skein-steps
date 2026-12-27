# Step `list_tools`

`GIVEN the tools of the server`

Give every tool of an MCP server as the server describes it, and the names alone.

## Parameters

None.

## Outputs

| Name | Type |
|---|---|
| `tools` | list |
| `names` | list[str] |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `mcp`: `tools`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the tools of the server
```

Package `skein-steps-mcp` · interface 1
