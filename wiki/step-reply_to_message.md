# Step `reply_to_message`

`THEN {text} is posted as a reply to {message:json}`

Post a reply in the thread of a message. A reply to a reply goes to the same thread. It is never repeated, because that would post it twice.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `text` | str | The message, in Slack's own markup. `&`, `<` and `>` are shown as they are. | required |
| `message` | json | The output `message` of a line that posted, or a row of `read_messages`. |   |

## Outputs

| Name | Type |
|---|---|
| `ts` | str |
| `channel` | str |
| `message` | dict |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `slack`: `chat_post_message`

Safe: no

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"channel": "dry-run", "message": {"channel": "dry-run", "ts": "dry-run"}, "ts": "dry-run"}
```

## Examples

```skein
THEN It is solved. is posted as a reply to {posted.message}
```

Package `skein-steps-slack` · interface 1
