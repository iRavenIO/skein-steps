# Step `open_issue`

`THEN the issue {summary} is opened in {project}`

Open an issue of the type Task in a project of Jira. The doc string is its description, as plain text.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `summary` | str | The title of the issue, one line. | required |
| `project` | str | The key of the project, such as `EX`. | required |

## Outputs

| Name | Type |
|---|---|
| `key` | str |
| `id` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `jira`: `create_issue`

Key of a bare `ONCE`: `{project} {summary}`

Safe: no

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"id": "dry-run", "key": "dry-run"}
```

## Examples

```skein
THEN the issue The report is empty is opened in EX
```

Package `skein-steps-jira` · interface 1
