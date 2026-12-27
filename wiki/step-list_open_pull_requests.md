# Step `list_open_pull_requests`

`GIVEN the open pull requests of {repo}`

List the open pull requests of a repository of GitHub, as a file of JSON lines with the common fields of each.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `repo` | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

## Outputs

| Name | Type |
|---|---|
| `file` | File |
| `count` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `github`: `pulls_list`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the open pull requests of octo/hello
```

Package `skein-steps-github` · interface 1
