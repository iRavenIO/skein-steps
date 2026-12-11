# Step `extract`

`WHEN {fields:list} are extracted from {text}`

Extract named values from a text with a model.

## Parameters

| Name | Type | Description |
|---|---|---|
| `fields` | list | The names of the values to extract, separated by commas. |
| `text` | str | The text to read. |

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
WHEN name, date are extracted from {mail.body}
```

Package `skein-steps-ai` · interface 0
