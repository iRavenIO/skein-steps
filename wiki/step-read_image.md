# Step `read_image`

`WHEN {fields:list} are read from the image {image:file}`

Read named values from an image with a model.

## Parameters

| Name | Type | Description |
|---|---|---|
| `fields` | list | The names of the values to read, separated by commas. |
| `image` | file | The image: JPEG, PNG, GIF or WebP. |

## Outputs

| Name | Type |
|---|---|
| `data` | dict |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `model`: `structured`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"data": {}}
```

## Examples

```gherkin
WHEN total, date are read from the image data/receipt.jpg
```

Package `skein-steps-ai` · interface 0
