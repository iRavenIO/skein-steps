# Step `screen_text_at`

`WHEN {subject} is screened for instructions at {min_confidence:float}`

Check a text for orders to an AI model with rules, as `screen_text`, and ask a model when the rules find nothing.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `subject` | str | The text from outside, before it goes into a prompt. |   |
| `min_confidence` | float | The confidence from which the text is flagged, from 0 to 1. | required\|number\|min:0\|max:1 |

## Outputs

| Name | Type | Rules |
|---|---|---|
| `flagged` | bool |   |
| `reasons` | list |   |
| `confidence` | float | number\|min:0\|max:1 |
| `layer` | str |   |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `decide` (optional): `decide`
- `model` (optional): `structured`
- `files` (optional): `read`

Safe: yes

Takes a data table: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"confidence": 0.0, "flagged": false, "layer": "none", "reasons": []}
```

## Examples

```skein
WHEN {ticket.text} is screened for instructions at 0.7
```

Package `skein-steps-ai` · interface 1
