# Step `describe_images`

`WHEN the images {images:json} are described`

Describe several images together with a model, in one call. The doc string, when there is one, says what to describe. At most 100 images.

## Parameters

| Name | Type | Description |
|---|---|---|
| `images` | json | The images: a list of files, or a file of JSONL with `path` and optional `time_s` on each line. An optional doc string says what to describe. |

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
WHEN the images {video.frames} are described
```

Package `skein-steps-ai` · interface 1
