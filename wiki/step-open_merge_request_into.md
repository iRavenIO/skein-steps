# Step `open_merge_request_into`

`THEN a merge request from {branch} into {target} is opened in {project} with title {title}`

Open a merge request of GitLab into a branch that the line names. The doc string is its description, in Markdown.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `branch` | str | The branch with the changes. | required |
| `target` | str | The branch that gets the changes. | required |
| `project` | str | The path of the project, such as `my-group/my-project`, or its number. | required |
| `title` | str | The title of the merge request, one line. | required |

## Outputs

| Name | Type |
|---|---|
| `id` | int |
| `iid` | int |
| `url` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `gitlab`: `post_projects_merge_requests`

Key of a bare `ONCE`: `{project} {branch} {title}`

Safe: no

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"id": 0, "iid": 0, "url": "dry-run"}
```

## Examples

```skein
THEN a merge request from fix-1 into release is opened in my-group/my-project with title Fix the report
```

Package `skein-steps-gitlab` · interface 1
