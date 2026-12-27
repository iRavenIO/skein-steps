# Step `read_merge_request_pipeline`

`GIVEN the pipeline of the merge request {id} of {project}`

Read the newest pipeline of a merge request of GitLab. Without one the status is `none`, and `passed` is false.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `id` | str | The number of the merge request in its project, the 12 of `!12`. | required\|int\|min:1\|convert |
| `project` | str | The path of the project, such as `my-group/my-project`, or its number. | required |

## Outputs

| Name | Type |
|---|---|
| `id` | int |
| `status` | str |
| `passed` | bool |
| `url` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `gitlab`: `get_projects_merge_requests_pipelines`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the pipeline of the merge request 12 of my-group/my-project
```

Package `skein-steps-gitlab` · interface 1
