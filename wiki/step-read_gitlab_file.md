# Step `read_gitlab_file`

`GIVEN the file {path} of {project} at {ref}`

Read a file from a repository of GitLab, byte for byte.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `path` | str | The path of the file in the repository. | required |
| `project` | str | The path of the project, such as `my-group/my-project`, or its number. | required |
| `ref` | str | A branch, a tag or a commit. | required |

## Outputs

| Name | Type |
|---|---|
| `file` | File |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `gitlab`: `get_projects_repository_files_by_file_path`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the file docs/index.md of my-group/my-project at main
```

Package `skein-steps-gitlab` · interface 1
