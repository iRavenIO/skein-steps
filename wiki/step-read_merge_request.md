# Step `read_merge_request`

`GIVEN the merge request {id} of {project}`

Read a merge request of GitLab: its common fields as plain values, and everything that GitLab gives as a file.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `id` | str | The number of the merge request in its project, the 12 of `!12`. | required\|int\|min:1\|convert |
| `project` | str | The path of the project, such as `my-group/my-project`, or its number. | required |

## Outputs

| Name | Type |
|---|---|
| `id` | int |
| `iid` | int |
| `title` | str |
| `description` | str |
| `state` | str |
| `draft` | bool |
| `author` | str |
| `source_branch` | str |
| `target_branch` | str |
| `labels` | list[str] |
| `sha` | str |
| `merged_at` | str |
| `url` | str |
| `file` | File |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `gitlab`: `get_projects_merge_requests_by_merge_request_iid`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the merge request 12 of my-group/my-project
```

Package `skein-steps-gitlab` · interface 1
