# Step `read_github_file`

`GIVEN the file {path} of {repo} at {ref}`

Read a file from a repository of GitHub, byte for byte.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `path` | str | The path of the file in the repository. | required |
| `repo` | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |
| `ref` | str | A branch, a tag or a commit. | required |

## Outputs

| Name | Type |
|---|---|
| `file` | File |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `github`: `repos_get_content`, `git_get_blob`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the file docs/index.md of octo/hello at main
```

Package `skein-steps-github` · interface 1
