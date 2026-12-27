# Step `workflow_run_failed`

`START when a workflow run fails in {repo}`

Match a workflow of GitHub Actions that runs because a run of another workflow of the repository failed.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `repo` | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

## Outputs

| Name | Type |
|---|---|
| `id` | int |
| `name` | str |
| `url` | str |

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
START when a workflow run fails in octo/hello
```

Package `skein-steps-github` · interface 1
