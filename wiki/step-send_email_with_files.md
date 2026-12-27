# Step `send_email_with_files`

`THEN the email {body} is sent to {to} with subject {subject} with the files {files:files}`

Send a message with files to one address.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `body` | str | The text of the message. |   |
| `to` | str | One address: `ann@example.com` or `Ann Lee <ann@example.com>`. | required |
| `subject` | str | The subject, one line. | required |
| `files` | files | The files to attach: a glob, or a list of files. |   |

## Outputs

| Name | Type |
|---|---|
| `id` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `email`: `send`

Key of a bare `ONCE`: `{to} {subject}`

Safe: no

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"id": "dry-run"}
```

## Examples

```skein
THEN the email {note.text} is sent to {config.boss} with subject The report with the files out/*.pdf
```

Package `skein-steps-email` · interface 1
