# Step `merge_request_opened`

`START when a merge request is opened in {project}`

Match a pipeline of GitLab CI for a merge request of the project. GitLab starts one when the merge request is opened and again after each push to it, and does not say which it is.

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
START when a merge request is opened in my-group/my-project
```

Package `skein-steps-gitlab` · interface 1
