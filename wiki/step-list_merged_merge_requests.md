# Step `list_merged_merge_requests`

`GIVEN the merge requests of {project} merged since {time}`

List the merge requests of a project of GitLab that were merged at a time or later, the oldest first: as a file of JSON lines, and as a list without the descriptions.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `project` | str | The path of the project, such as `my-group/my-project`, or its number. | required |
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

- `gitlab`: `get_projects_merge_requests`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the merge requests of my-group/my-project merged since 2026-12-01
```

Package `skein-steps-gitlab` · interface 1
