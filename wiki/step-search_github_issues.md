# Step `search_github_issues`

`GIVEN the issues of {repo} matching {query}`

Find the issues of a repository of GitHub, as a file of JSON lines with the common fields of each. `complete` is false when GitHub did not give all of them.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `repo` | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |
| `query` | str | Words, and the terms of GitHub's search such as `is:open`. | required |

## Outputs

| Name | Type |
|---|---|
| `file` | File |
| `count` | int |
| `complete` | bool |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `github`: `search_issues_and_pull_requests`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the issues of octo/hello matching empty report is:open
```

Package `skein-steps-github` · interface 1
