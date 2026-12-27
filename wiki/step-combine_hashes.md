# Step `combine_hashes`

`THEN the hashes {hashes:list} are combined`

Give the SHA-256 of the chunk hashes joined in order. It is a hash of the list of chunk hashes, not the SHA-256 of the file itself: two files with the same chunks have the same combined hash, and a file cut in other chunks has another.

## Parameters

| Name | Type | Description |
|---|---|---|
| `hashes` | list | The hashes to combine, in order: the results of an outline of `hash_chunk`. |

## Outputs

| Name | Type |
|---|---|
| `sha256` | str |

## Codes

None besides 0 (ok) and 1 (failed).

## Drivers

None.

Safe: yes

Retry: the default for the step's safety

Timeout: 300 s

## Dry outputs

None.

## Examples

```skein
THEN the hashes {hashed.results} are combined
```

Package `skein-steps-data` · interface 1
