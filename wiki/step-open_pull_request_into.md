# Step `open_pull_request_into`

`THEN a pull request from {branch} into {target} is opened in {repo} with title {title}`

Open a pull request of GitHub into a branch that the line names. The doc string is its description, in Markdown.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `branch` | str | The branch with the changes. From a fork: `owner:branch`. | required |
| `target` | str | The branch that gets the changes. | required |
| `repo` | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |
| `title` | str | The title of the pull request, one line. | required |

## Outputs

| Name | Type |
|---|---|
| `id` | int |
| `number` | int |
| `url` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `github`: `pulls_create`

Key of a bare `ONCE`: `{repo} {branch} {title}`

Safe: no

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"id": 0, "number": 0, "url": "dry-run"}
```

## Examples

```skein
THEN a pull request from fix-1 into release is opened in octo/hello with title Fix the report
```

Package `skein-steps-github` · interface 1
