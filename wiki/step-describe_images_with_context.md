# Step `describe_images_with_context`

`WHEN the images {images:json} are described with the context {context}`

Describe several images together with a model, with a text that helps to read them.

## Parameters

| Name | Type | Description |
|---|---|---|
| `images` | json | The images: a list of files, or a file of JSONL with `path` and optional `time_s` on each line. An optional doc string says what to describe. |
| `context` | str | Text that helps to read the images, for example a transcript. |

## Outputs

| Name | Type | Rules |
|---|---|---|
| `text` | str | required\|text |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `model`: `complete`
- `files`: `rows`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"text": "(dry run)"}
```

## Examples

```skein
WHEN the images {video.frames} are described with the context {speech.text}
```

Package `skein-steps-ai` · interface 1
