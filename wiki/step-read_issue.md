# Step `read_issue`

`GIVEN the issue {key}`

Read an issue of Jira: its common fields as plain values, and everything that Jira gives as a file.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `key` | str | The key of the issue, such as `EX-1`. | required |

## Outputs

| Name | Type |
|---|---|
| `key` | str |
| `summary` | str |
| `description` | str |
| `status` | str |
| `type` | str |
| `labels` | list[str] |
| `assignee` | str |
| `file` | File |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `jira`: `get_issue`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the issue EX-1
```

Package `skein-steps-jira` · interface 1
