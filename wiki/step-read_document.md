# Step `read_document`

`GIVEN the document {data:file}`

Give the mapping in a JSON or YAML file. A file that holds a list is for `read_rows`.

## Parameters

| Name | Type | Description |
|---|---|---|
| `data` | file | The JSON or YAML file that holds one mapping. |

## Outputs

| Name | Type |
|---|---|
| `document` | dict |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `files`: `read`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```gherkin
GIVEN the document data/settings.yaml
```

Package `skein-steps-data` · interface 0
