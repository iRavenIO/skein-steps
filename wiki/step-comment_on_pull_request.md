# Step `comment_on_pull_request`

`THEN {text} is posted as a comment on the pull request {id} of {repo}`

Post a comment on a pull request of GitHub. It is never repeated, because that would post it twice.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `text` | str | The comment, in Markdown. |   |
| `id` | str | The number of the pull request, the 12 of `#12`. | required\|int\|min:1\|convert |
| `repo` | str | The repository, as `owner/name`. | required\|regex:[^/\s]+/[^/\s]+ |

## Outputs

| Name | Type |
|---|---|
| `id` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `github`: `issues_create_comment`

Safe: no

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"id": 0}
```

## Examples

```skein
THEN Thank you. is posted as a comment on the pull request 12 of octo/hello
```

Package `skein-steps-github` · interface 1
