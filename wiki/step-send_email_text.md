# Step `send_email_text`

`THEN the email is sent to {to} with subject {subject}`

Send the doc string of the line as a message to one address.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `to` | str | One address: `ann@example.com` or `Ann Lee <ann@example.com>`. | required |
| `subject` | str | The subject, one line. | required |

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
THEN the email is sent to {ticket.email} with subject We got your question
```

Package `skein-steps-email` · interface 1
