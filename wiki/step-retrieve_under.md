# Step `retrieve_under`

`GIVEN the {k:int} passages about {text} under {under} from {index:file}`

Find the passages that best match a text, as `retrieve` does, among the documents whose path starts with `under`. When there are none, `file` is empty and `best` is empty.

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `k` | int | How many passages (1 to 50). | required\|int\|min:1\|max:50 |
| `text` | str | What to look for: a question or a few words. |   |
| `under` | str | The start of the path of a document, such as `docs/billing/`, or several with commas. |   |
| `index` | file | The `index` of `index_documents`. |   |

## Outputs

| Name | Type | Rules |
|---|---|---|
| `file` | File |   |
| `sources` | list[str] |   |
| `best` | str | text |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `search`: `query`
- `files`: `write`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"best": "", "file": {"$file": "passages.md"}, "sources": []}
```

## Examples

```skein
GIVEN the 3 passages about {ticket.text} under docs/{ticket.team}/ from {d.index}
```

Package `skein-steps-ai` · interface 1
