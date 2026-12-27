# Step `list_merged_pull_requests`

`GIVEN the pull requests of {repo} merged since {time}`

List the pull requests of a repository of GitHub that were merged at a time or later, the oldest first: as a file of JSON lines, and as a list without the descriptions.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `repo` | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |
| `time` | str | A date or a time as in ISO 8601, in UTC when it names no zone. |   |

## Outputs

| Name | Type |
|---|---|
| `file` | File |
| `items` | list |
| `count` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `github`: `pulls_list`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the pull requests of octo/hello merged since 2026-12-01
```

Package `skein-steps-github` · interface 1
