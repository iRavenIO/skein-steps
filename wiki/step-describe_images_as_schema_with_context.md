# Step `describe_images_as_schema_with_context`

`WHEN the images {images:json} are described as {schema:json} with the context {context}`

Describe several images together with a model, with a text that helps to read them, and answer in the shape of a JSON schema.

## Parameters

| Name | Type | Description |
|---|---|---|
| `images` | json | The images: a list of files, or a file of JSONL with `path` and optional `time_s` on each line. An optional doc string says what to describe. |
| `schema` | json | The JSON schema of the answer: a `{config.…}` value or a JSON file from another step. |
| `context` | str | Text that helps to read the images, for example a transcript. |

## Outputs

| Name | Type |
|---|---|
| `data` | dict |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `model`: `structured`
- `files`: `rows`, `read`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"data": {}}
```

## Examples

```skein
WHEN the images {video.frames} are described as {config.scene_schema} with the context {speech.text}
```

Package `skein-steps-ai` · interface 1
