# Step `upload_file`

`THEN the file {file:file} is uploaded to the channel {channel}`

Upload a file to Slack and show it in a channel. It is never repeated, because that would show it twice.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `file` | file | The file. It keeps its name. |   |
| `channel` | str | The id of a channel, such as `C123ABC456`, or of a user. | required |

## Outputs

| Name | Type |
|---|---|
| `id` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `slack`: `files_upload`

Safe: no

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"id": "dry-run"}
```

## Examples

```skein
THEN the file out/report.pdf is uploaded to the channel {config.channel}
```

Package `skein-steps-slack` · interface 1
