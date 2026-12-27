# Step `pull_request_merged`

`START when a pull request is merged in {repo}`

Match a workflow of GitHub Actions that runs because a pull request of the repository was merged. One that was closed without a merge does not count.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `repo` | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

## Outputs

| Name | Type |
|---|---|
| `number` | int |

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
START when a pull request is merged in octo/hello
```

Package `skein-steps-github` · interface 1
