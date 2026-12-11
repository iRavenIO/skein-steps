# Step `data_echo`

`THEN data echo {text}`

Give the text back as an output.

## Parameters

| Name | Type | Description |
|---|---|---|
| `text` | str | The text to give back. |

## Outputs

| Name | Type |
|---|---|
| `text` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

None.

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```gherkin
THEN data echo hello
```

Package `skein-steps-data` · interface 0
