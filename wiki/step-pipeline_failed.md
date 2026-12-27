# Step `pipeline_failed`

`START when a pipeline fails in {project}`

Match a failed pipeline of the project. GitLab CI has no variable for that, so the job sets `pipeline_status` to `failed` itself and runs with `when: on_failure`.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `project` | str | The path of the project, such as `my-group/my-project`. Not its number. | required |

## Outputs

| Name | Type |
|---|---|
| `id` | int |
| `url` | str |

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
START when a pipeline fails in my-group/my-project
```

Package `skein-steps-gitlab` · interface 1
