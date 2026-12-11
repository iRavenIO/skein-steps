# Step `count_rows`

`WHEN the rows of {data:file} are counted`

Count the items of a list file by streaming it: memory does not grow with the file.

## Parameters

| Name | Type | Description |
|---|---|---|
| `data` | file | The list file to count. |

## Outputs

| Name | Type |
|---|---|
| `count` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `files`: `rows`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```gherkin
WHEN the rows of data/tickets.csv are counted
```

Package `skein-steps-data` · interface 0
