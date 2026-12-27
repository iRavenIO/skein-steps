# Step `classify`

`WHEN {subject} is classified as one of {labels:any}`

Classify a text as one of a list of labels, with a probability for each label.

## Parameters

| Name | Type | Description |
|---|---|---|
| `subject` | str | The text to classify. |
| `labels` | any | The labels: a text with commas, a list of texts or of objects with `label`, `description` and `examples`, or a `File` that holds such a list. |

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
WHEN {ticket.text} is classified as one of bug, billing, question
WHEN {ticket.text} is classified as one of {config.ticket_labels}
```

Package `skein-steps-ai` · interface 1
