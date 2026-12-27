# Step `describe_image`

`WHEN the image {image:file} is described`

Describe an image with a model. The doc string, when there is one, says what to describe; without one the model describes the whole image.

## Parameters

| Name | Type | Description |
|---|---|---|
| `image` | file | The image: JPEG, PNG, GIF or WebP. An optional doc string says what to describe. |

## Outputs

| Name | Type | Rules |
|---|---|---|
| `description` | str | required\|text |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `model`: `complete`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"description": "(dry run)"}
```

## Examples

```skein
WHEN the image data/photo.jpg is described
```

Package `skein-steps-ai` · interface 1
