# Step `send_email`

`THEN the email {body} is sent to {to} with subject {subject}`

Send a message to one address. The id is the one the mail server took, not a proof that the message arrived.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `body` | str | The text of the message. |   |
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
THEN the email {answer.text} is sent to {ticket.email} with subject Your question
```

Package `skein-steps-email` · interface 1
