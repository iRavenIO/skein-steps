# Step `read_pull_request_diff`

`GIVEN the diff of the pull request {id} of {repo}`

Read the changes of a pull request of GitHub, as a file in the form of `git diff`. `left_out` names the files whose changes GitHub does not give: too large, or not a text.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `id` | str | The number of the pull request, the 12 of `#12`. | required\|int\|min:1\|convert |
| `repo` | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

## Outputs

| Name | Type |
|---|---|
| `file` | File |
| `count` | int |
| `left_out` | list[str] |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `github`: `pulls_list_files`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the diff of the pull request 12 of octo/hello
```

Package `skein-steps-github` · interface 1
