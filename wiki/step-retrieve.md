# Step `retrieve`

`GIVEN the {k:int} passages about {text} from {index:file}`

Find the passages of the indexed documents that best match a text. They are written to `passages.md`, each as `<passage source="…">…</passage>`, best first; `sources` lists their documents in order and `best` is the source of the first (empty when nothing matched).

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `k` | int | How many passages (1 to 50). | required\|int\|min:1\|max:50 |
| `text` | str | What to look for: a question or a few words. |   |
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
GIVEN the 3 passages about {ticket.text} from {docs.index}
```

Package `skein-steps-ai` · interface 1
