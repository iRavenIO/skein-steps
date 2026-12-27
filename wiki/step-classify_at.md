# Step `classify_at`

`WHEN {subject} is classified as one of {labels:any} at {min_confidence:float}`

Classify a text as one of a list of labels, and say whether the label is sure.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `subject` | str | The text to classify. |   |
| `labels` | any | The labels: a text with commas, a list of texts or of objects with `label`, `description` and `examples`, or a `File` that holds such a list. |   |
| `min_confidence` | float | The confidence from which the label is sure, from 0 to 1. | required\|number\|min:0\|max:1 |

## Outputs

| Name | Type | Rules |
|---|---|---|
| `label` | str |   |
| `reason` | str |   |
| `probs` | dict |   |
| `confidence` | float | required\|number\|min:0\|max:1 |
| `calibrated` | bool |   |
| `sure` | bool |   |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `decide` (optional): `decide`
- `model` (optional): `structured`
- `files` (optional): `read`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"calibrated": false, "confidence": 0.0, "label": "", "probs": {}, "reason": "", "sure": true}
```

## Examples

```skein
WHEN {ticket.text} is classified as one of bug, billing, question at 0.7
WHEN {ticket.text} is classified as one of {config.ticket_labels} at 0.7
```

Package `skein-steps-ai` · interface 1
