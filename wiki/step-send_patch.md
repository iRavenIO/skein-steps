# Step `send_patch`

`WHEN {body:any} is sent with PATCH to {url}`

Change a part of what is at an address of a REST API. It is never repeated, because sending it twice can do the thing twice. A doc string holds headers, as YAML.

## Parameters

| Name | Type | Description |
|---|---|---|
| `body` | any | What to send, as JSON: a value such as `{input.note}`, or a text. A text is sent as a JSON text, also when it looks like JSON. A file cannot be sent. |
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

- `http`: `patch`

Safe: no

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"body": "", "file": {"$file": "response.json"}, "json": null, "only_in_file": false, "status": 200}
```

## Examples

```skein
WHEN {input.change} is sent with PATCH to /notes/7
```

Package `skein-steps-http` · interface 1
