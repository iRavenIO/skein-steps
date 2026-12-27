# Step `read_pull_request_checks`

`GIVEN the checks of the pull request {id} of {repo}`

Read the checks of the last commit of a pull request of GitHub. `status` is `failure`, `pending`, `success`, or `none` without checks; `passed` is true only for `success`.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `id` | str | The number of the pull request, the 12 of `#12`. | required\|int\|min:1\|convert |
| `repo` | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

## Outputs

| Name | Type |
|---|---|
| `status` | str |
| `passed` | bool |
| `failed` | list[str] |
| `file` | File |
| `count` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `github`: `pulls_get`, `checks_list_for_ref`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the checks of the pull request 12 of octo/hello
```

Package `skein-steps-github` · interface 1
