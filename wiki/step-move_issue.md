# Step `move_issue`

`THEN the issue {key} is moved to {status}`

Move an issue of Jira to a status, in one transition. An issue that has the status already stays as it is, and `moved` is false.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `key` | str | The key of the issue, such as `EX-1`. | required |
| `status` | str | The name of a status, in capitals or not, such as `Done`. | required |

## Outputs

| Name | Type |
|---|---|
| `status` | str |
| `moved` | bool |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `jira`: `get_issue`, `get_transitions`, `do_transition`

Safe: no

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"moved": false, "status": "dry-run"}
```

## Examples

```skein
THEN the issue EX-1 is moved to Done
```

Package `skein-steps-jira` · interface 1
