# Step `judge`

`THEN {answer} is judged with the rubric`

Judge a value with a rubric (the doc string of the line). Code 2 when it fails.

## Parameters

| Name | Type | Description |
|---|---|---|
| `answer` | str | The value to judge. The rubric is the doc string of the line. |

## Outputs

| Name | Type | Rules |
|---|---|---|
| `passed` | bool |   |
| `score` | float | required\|number\|min:0\|max:1 |
| `reason` | str |   |
| `issues` | list |   |

## Codes

| Code | Name |
|---|---|
| 2 | rejected |

## Drivers

- `model`: `structured`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"issues": [], "passed": true, "reason": "", "score": 1.0}
```

## Examples

```skein
THEN {fix.patch} is judged with the rubric
```

Package `skein-steps-ai` · interface 1
