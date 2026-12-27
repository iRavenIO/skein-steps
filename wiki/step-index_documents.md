# Step `index_documents`

`GIVEN the documents {docs:files}`

Index documents for `retrieve`. The index is a folder of two files; `index` is the file `terms.json` and `passages` the other, which the result cache keeps next to it.

## Parameters

| Name | Type | Description |
|---|---|---|
| `docs` | files | The documents to index: a list of files (Markdown or text). |

## Outputs

| Name | Type |
|---|---|
| `index` | File |
| `passages` | File |
| `documents` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `search`: `build`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"documents": 0, "index": {"$file": "terms.json"}, "passages": {"$file": "passages.jsonl"}}
```

## Examples

```skein
GIVEN the documents {found.paths}
```

Package `skein-steps-ai` · interface 1
