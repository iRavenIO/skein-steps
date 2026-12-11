# Step `hash_chunk`

`WHEN {piece:chunk} is hashed`

Give the SHA-256 (hex) of the bytes of a chunk, read in blocks.

## Parameters

| Name | Type | Description |
|---|---|---|
| `piece` | chunk | The chunk to hash: the item of an outline with `IN CHUNKS OF`. |

## Outputs

| Name | Type |
|---|---|
| `sha256` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

- `files`: `read_range`

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```gherkin
WHEN {piece} is hashed
```

Package `skein-steps-data` · interface 0
