# Step `transcribe`

`WHEN the audio {audio:file} is transcribed`

Transcribe a recording with the `speech` driver. The whole text goes to a file; `text`

## Parameters

| Name | Type | Description |
|---|---|---|
| `audio` | file | The recording; the formats depend on the provider (mp3, wav, m4a, ogg, flac). |

## Outputs

| Name | Type | Rules |
|---|---|---|
| `transcript` | File |   |
| `text` | str | text\|max:65536 |
| `characters` | int | int\|min:0 |
| `language` | str |   |
| `duration_s` | float | number\|min:0 |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `speech`: `transcribe`
- `files`: `write`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"characters": 0, "duration_s": 0.0, "language": "", "text": "", "transcript": {"$file": "transcript.txt"}}
```

## Examples

```gherkin
WHEN the audio data/call.mp3 is transcribed
```

Package `skein-steps-ai` · interface 0
