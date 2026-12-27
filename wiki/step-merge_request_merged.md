# Step `merge_request_merged`

`START when a merge request is merged in {project}`

Match a pipeline of GitLab CI for the merge commit of a merge request of the project. The commit must have the message that GitLab writes by itself.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `project` | str | The path of the project, such as `my-group/my-project`. Not its number. | required |

## Outputs

| Name | Type |
|---|---|
| `iid` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

None.

Safe: yes

Retry: the default for the step's safety

Timeout: 60 s

## Dry outputs

None.

## Examples

```skein
START when a merge request is merged in my-group/my-project
```

Package `skein-steps-gitlab` · interface 1
