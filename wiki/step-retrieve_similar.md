# Step `retrieve_similar`

`GIVEN the {k:int} items most like {query} from {db:file} in {collection}`

Find the items whose meaning is nearest to a text. `file` has one line per item with `id`, `distance` and `metadata`, the nearest first; `ids` lists them and `best` is the first (empty when nothing matched). The doc string, when there is one, is a JSON object: only items whose metadata has these values are kept. The search can be approximate (vec1).

## Parameters

| Name | Type | Description | Rules |
|---|---|---|---|
| `k` | int | How many items (1 to 1000). | required\|int\|min:1\|max:1000 |
| `query` | str | The text to compare with. |   |
| `db` | file | The `db` of `index_vectors`. |   |
| `collection` | str | The `collection` of `index_vectors`. |   |

## Outputs

| Name | Type |
|---|---|
| `file` | File |
| `ids` | list[str] |
| `best` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `model`: `embed`
- `vectors`: `query`
- `files`: `writer`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

```json
{"best": "", "file": {"$file": "similar.jsonl"}, "ids": []}
```

## Examples

```skein
GIVEN the 3 items most like {ticket.text} from {past.db} in {past.collection}
```

Package `skein-steps-ai` · interface 1
