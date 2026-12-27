# Step `open_github_issue`

`THEN the issue {title} is opened in {repo}`

Open an issue in a repository of GitHub. The doc string is its description, in Markdown.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `title` | str | The title of the issue, one line. | required |
| `repo` | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

## Outputs

| Name | Type |
|---|---|
| `id` | int |
| `number` | int |
| `url` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `github`: `issues_create`

Key of a bare `ONCE`: `{repo} {title}`

Safe: no

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"id": 0, "number": 0, "url": "dry-run"}
```

## Examples

```skein
THEN the issue The report is empty is opened in octo/hello
```

Package `skein-steps-github` · interface 1
