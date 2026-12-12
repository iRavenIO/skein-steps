# Step `ask`

`WHEN the model is asked {prompt}`

Ask a model a question and give its answer as text (up to 64 KiB).

## Parameters

| Name | Type | Description |
|---|---|---|
| `prompt` | str | The question or instruction for the model. |

## Outputs

| Name | Type |
|---|---|
| `answer` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `model`: `complete`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"answer": ""}
```

## Examples

```gherkin
WHEN the model is asked What is a good name for a cat?
```

Package `skein-steps-ai` · interface 0
