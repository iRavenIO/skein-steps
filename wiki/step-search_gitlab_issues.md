# Step `search_gitlab_issues`

`GIVEN the issues of {project} matching {query}`

Find the issues of a project of GitLab by words, open and closed ones, as a file of JSON lines with the common fields of each.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `project` | str | The path of the project, such as `my-group/my-project`, or its number. | required |
| `query` | str | Words that the title or the description has. | required |

## Outputs

| Name | Type |
|---|---|
| `file` | File |
| `count` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `gitlab`: `get_projects_issues`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the issues of my-group/my-project matching empty report
```

Package `skein-steps-gitlab` · interface 1
