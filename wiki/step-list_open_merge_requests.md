# Step `list_open_merge_requests`

`GIVEN the open merge requests of {project}`

List the open merge requests of a project of GitLab, as a file of JSON lines with the common fields of each.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `project` | str | The path of the project, such as `my-group/my-project`, or its number. | required |

## Outputs

| Name | Type |
|---|---|
| `file` | File |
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
GIVEN the open merge requests of my-group/my-project
```

Package `skein-steps-gitlab` · interface 1
