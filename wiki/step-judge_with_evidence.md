# Step `judge_with_evidence`

`THEN {answer} is judged against {evidence:any} with the rubric`

Judge a value against evidence, a text or a text file, with a rubric (the doc string of the line). Code 2 when it fails.

## Parameters

| Name | Type | Description |
|---|---|---|
| `answer` | str | The value to judge. The rubric is the doc string of the line. |
| `evidence` | any | What the answer may claim: a text, or a `File` that holds it. |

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
- `files`: `read`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"issues": [], "passed": true, "reason": "", "score": 1.0}
```

## Examples

```skein
THEN {reply.text} is judged against {passages.file} with the rubric
```

Package `skein-steps-ai` · interface 1
