# Step `post_message`

`THEN {text} is posted to the channel {channel}`

Post a message to a channel of Slack. It is never repeated, because that would post it twice.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `text` | str | The message, in Slack's own markup. `&`, `<` and `>` are shown as they are. | required |
| `channel` | str | The id of a channel, such as `C123ABC456`, or of a user. | required |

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
THEN The report is ready. is posted to the channel {config.channel}
```

Package `skein-steps-slack` · interface 1
