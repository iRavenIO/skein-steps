# Step `list_files`

`GIVEN the files matching {pattern}`

Give the sorted paths of the files that match a glob.

## Parameters

| Name | Type | Description |
|---|---|---|
| `pattern` | str | A glob, relative to the `root` of the files driver; `**` for any depth. |

## Outputs

| Name | Type |
|---|---|
| `paths` | list |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `files`: `list`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```gherkin
GIVEN the files matching docs/*.md
```

Package `skein-steps-data` · interface 0
