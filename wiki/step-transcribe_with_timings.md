# Step `transcribe_with_timings`

`WHEN the audio {audio:file} is transcribed with timings`

Transcribe a recording or a video and give the time of each part.

## Parameters

| Name | Type | Description |
|---|---|---|
| `audio` | file | The recording; the formats depend on the provider (mp3, wav, m4a, ogg, flac). Or a video (mp4, mov, mkv, webm). |

## Outputs

| Name | Type | Rules |
|---|---|---|
| `transcript` | File |   |
| `text` | str | text\|max:65536 |
| `characters` | int | int\|min:0 |
| `language` | str |   |
| `duration_s` | float | number\|min:0 |
| `segments` | File |   |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `speech`: `transcribe`
- `files`: `write`

Safe: yes

Retry: the default for the step's safety

Timeout: 600 s

## Dry outputs

```json
{"characters": 0, "duration_s": 0.0, "language": "", "segments": {"$file": "segments.jsonl"}, "text": "", "transcript": {"$file": "transcript.txt"}}
```

## Examples

```skein
WHEN the audio data/demo.mp4 is transcribed with timings
```

Package `skein-steps-ai` · interface 1
