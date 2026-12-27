# Step `read_comments`

`GIVEN the comments of the issue {key}`

Read the comments of an issue of Jira, as a file of JSON lines, the oldest first.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `key` | str | The key of the issue, such as `EX-1`. | required |

## Outputs

| Name | Type |
|---|---|
| `file` | File |
| `count` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `jira`: `get_comments`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the comments of the issue EX-1
```

Package `skein-steps-jira` · interface 1
