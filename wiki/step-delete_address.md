# Step `delete_address`

`WHEN a DELETE is sent to {url}`

Delete what is at an address of a REST API, without a body. A doc string holds headers, as YAML.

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

- `http`: `delete`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"body": "", "file": {"$file": "response.json"}, "json": null, "only_in_file": false, "status": 200}
```

## Examples

```skein
WHEN a DELETE is sent to /notes/7
```

Package `skein-steps-http` · interface 1
