# Step `search_issues`

`GIVEN the issues matching {jql}`

Find the issues of Jira that match a search, as a file of JSON lines with the common fields of each.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `jql` | str | A search in Jira's query language, JQL. | required |

## Outputs

| Name | Type |
|---|---|
| `file` | File |
| `count` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `jira`: `search_and_reconsile_issues_using_jql`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
GIVEN the issues matching project = EX AND status = Done
```

Package `skein-steps-jira` · interface 1
