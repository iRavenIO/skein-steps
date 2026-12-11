# Step `classify`

`WHEN {text} is classified as one of {labels:list}`

Classify a text as one of a list of labels with a model.

## Parameters

| Name | Type | Description |
|---|---|---|
| `text` | str | The text to classify. |
| `labels` | list | The labels to choose from, separated by commas. |

## Outputs

| Name | Type |
|---|---|
| `label` | str |
| `reason` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `model`: `structured`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"label": "", "reason": ""}
```

## Examples

```gherkin
WHEN {ticket.text} is classified as one of bug, billing, question
```

Package `skein-steps-ai` · interface 0
