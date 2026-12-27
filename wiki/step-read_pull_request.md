# Step `read_pull_request`

`GIVEN the pull request {id} of {repo}`

Read a pull request of GitHub: its common fields as plain values, and everything that GitHub gives as a file.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `id` | str | The number of the pull request, the 12 of `#12`. | required\|int\|min:1\|convert |
| `repo` | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

## Outputs

| Name | Type |
|---|---|
| `id` | int |
| `number` | int |
| `title` | str |
| `description` | str |
| `state` | str |
| `draft` | bool |
| `author` | str |
| `source_branch` | str |
| `target_branch` | str |
| `labels` | list[str] |
| `sha` | str |
| `merged_at` | str |
| `url` | str |
| `file` | File |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `github`: `pulls_get`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the pull request 12 of octo/hello
```

Package `skein-steps-github` · interface 1
