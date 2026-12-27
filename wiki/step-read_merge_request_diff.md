# Step `read_merge_request_diff`

`GIVEN the diff of the merge request {id} of {project}`

Read the changes of a merge request of GitLab, as a file in the form of `git diff`. `left_out` names the files whose changes GitLab does not give, because they are too large.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `id` | str | The number of the merge request in its project, the 12 of `!12`. | required\|int\|min:1\|convert |
| `project` | str | The path of the project, such as `my-group/my-project`, or its number. | required |

## Outputs

| Name | Type |
|---|---|
| `file` | File |
| `count` | int |
| `left_out` | list[str] |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `gitlab`: `get_projects_merge_requests_diffs`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the diff of the merge request 12 of my-group/my-project
```

Package `skein-steps-gitlab` · interface 1
