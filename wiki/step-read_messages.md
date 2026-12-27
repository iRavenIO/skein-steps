# Step `read_messages`

`GIVEN the messages of the channel {channel} since {time}`

Read the messages of a channel after a time, as a file of JSON lines, the oldest first. The replies in a thread are not among them.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `channel` | str | The id of a channel, such as `C123ABC456`, or of a user. | required |
| `time` | str | A date or a time as in ISO 8601, in UTC when it names no zone, or the `ts` of a message. |   |

## Outputs

| Name | Type |
|---|---|
| `file` | File |
| `count` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `slack`: `conversations_history`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the messages of the channel {config.channel} since 2026-12-01
```

Package `skein-steps-slack` · interface 1
