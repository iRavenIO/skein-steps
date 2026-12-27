# Step `comment_on_merge_request`

`THEN {text} is posted as a comment on the merge request {id} of {project}`

Post a comment on a merge request of GitLab. It is never repeated, because that would post it twice.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `text` | str | The comment, in Markdown. |   |
| `id` | str | The number of the merge request in its project, the 12 of `!12`. | required\|int\|min:1\|convert |
| `project` | str | The path of the project, such as `my-group/my-project`, or its number. | required |

## Outputs

| Name | Type |
|---|---|
| `id` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `gitlab`: `post_projects_merge_requests_notes`

Safe: no

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"id": 0}
```

## Examples

```skein
THEN Thank you. is posted as a comment on the merge request 12 of my-group/my-project
```

Package `skein-steps-gitlab` · interface 1
