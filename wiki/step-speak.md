# Step `speak`

`WHEN {text} is spoken into {name}`

Say a text with the `speech` driver and write the audio to a file of the work directory. The extension of the name is the audio format; the voice is the binding's `voice` setting.

## Parameters

| Name | Type | Description |
|---|---|---|
| `text` | str | The text to say. |
| `name` | str | The audio file name with its extension (mp3, wav, ...). A name, not a path. |

## Outputs

| Name | Type | Rules |
|---|---|---|
| `audio` | File |   |
| `bytes` | int | int\|min:0 |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `speech`: `speak`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"audio": {"$file": "speech.mp3"}, "bytes": 0}
```

## Examples

```skein
WHEN {answer.text} is spoken into answer.mp3
```

Package `skein-steps-ai` · interface 1
