# Step `get_response`

`GIVEN the response of GET {url}`

Read an address of a REST API. An answer above 64 KiB, or one that is neither JSON nor text, is only in the file. A doc string holds headers, as YAML.

## Parameters

| Name | Type | Description |
|---|---|---|
| `url` | str | A path below the `base_url` of the binding, or a whole address. |

## Outputs

| Name | Type |
|---|---|
| `status` | int |
| `body` | str |
| `json` | any |
| `file` | File |
| `only_in_file` | bool |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `http`: `get`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the response of GET /notes/7
```

Package `skein-steps-http` · interface 1
