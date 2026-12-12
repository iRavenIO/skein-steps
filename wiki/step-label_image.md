# Step `label_image`

`WHEN the image {image:file} is labelled as one of {labels:list}`

Label an image as one of a list of labels with a model.

## Parameters

| Name | Type | Description |
|---|---|---|
| `image` | file | The image: JPEG, PNG, GIF or WebP. |
| `labels` | list | The labels to choose from, separated by commas. |

## Outputs

| Name | Type | Rules |
|---|---|---|
| `label` | str | required\|text |
| `reason` | str |   |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `model`: `structured`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"label": "(dry run)", "reason": ""}
```

## Examples

```gherkin
WHEN the image data/photo.jpg is labelled as one of damaged, intact
```

Package `skein-steps-ai` · interface 0
