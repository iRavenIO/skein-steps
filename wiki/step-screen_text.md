# Step `screen_text`

`WHEN {subject} is screened for instructions`

Check a text for orders to an AI model with rules: known phrases, hidden characters and hidden markup. No model is asked.

## Parameters

| Name | Type | Description |
|---|---|---|
| `subject` | str | The text from outside, before it goes into a prompt. |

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
WHEN {ticket.text} is screened for instructions
```

Package `skein-steps-ai` · interface 1
