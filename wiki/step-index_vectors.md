# Step `index_vectors`

`GIVEN the vectors of {items:file} are indexed in {collection}`

Index items for `retrieve_similar`: the `model` driver embeds each `text`, and the `vectors` driver keeps the vectors in the SQLite file `db`. The fields other than `id` and `text` are kept as metadata. The file is read in batches of 64 texts; the doc string, when there is one, is another batch size.

## Parameters

| Name | Type | Description |
|---|---|---|
| `items` | file | A JSONL or CSV file of records with `id`, `text` and any other fields. |
| `collection` | str | The name of the collection: a letter, then letters, digits and _. |

## Outputs

| Name | Type |
|---|---|
| `db` | File |
| `collection` | str |
| `count` | int |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `model`: `embed`
- `vectors`: `upsert`
- `files`: `rows`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"collection": "", "count": 0, "db": {"$file": "vectors.db"}}
```

## Examples

```skein
GIVEN the vectors of data/past.jsonl are indexed in tickets
```

Package `skein-steps-ai` · interface 1
