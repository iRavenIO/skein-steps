# Step `comment_on_issue`

`THEN {text} is posted as a comment on the issue {key}`

Post a comment on an issue of Jira. It is never repeated, because that would post it twice.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `text` | str | The comment, as plain text. |   |
| `key` | str | The key of the issue, such as `EX-1`. | required |

## Outputs

| Name | Type |
|---|---|
| `id` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `jira`: `add_comment`

Safe: no

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"id": "dry-run"}
```

## Examples

```skein
THEN Fixed in 1.2. is posted as a comment on the issue EX-1
```

Package `skein-steps-jira` · interface 1
