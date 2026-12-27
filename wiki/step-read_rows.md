# Step `read_rows`

`GIVEN the rows read from {data:file}`

Give every item of a list file. For small files: the outputs are limited to `max_output_bytes`; for large files run an outline over the file.

## Parameters

| Name | Type | Description |
|---|---|---|
| `data` | file | The CSV, TSV, JSON, JSONL or YAML file to read. |

## Outputs

| Name | Type |
|---|---|
| `rows` | list |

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

```skein
GIVEN the rows read from data/tickets.csv
```

Package `skein-steps-data` · interface 1
