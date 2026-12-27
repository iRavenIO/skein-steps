# Step `open_gitlab_issue`

`THEN the issue {title} is opened in {project}`

Open an issue in a project of GitLab. The doc string is its description, in Markdown.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `title` | str | The title of the issue, one line. | required |
| `project` | str | The path of the project, such as `my-group/my-project`, or its number. | required |

## Outputs

| Name | Type |
|---|---|
| `id` | int |
| `iid` | int |
| `url` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `gitlab`: `post_projects_issues`

Key of a bare `ONCE`: `{project} {title}`

Safe: no

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"id": 0, "iid": 0, "url": "dry-run"}
```

## Examples

```skein
THEN the issue The report is empty is opened in my-group/my-project
```

Package `skein-steps-gitlab` · interface 1
