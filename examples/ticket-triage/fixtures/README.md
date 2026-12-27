# `fixtures`

Stand-ins for the drivers, so that the flows run without a key, and the past tickets of the similarity search.

## Contents

| File | What it is |
|---|---|
| [model.yaml](model.yaml) | Scripted answers of the fake model, in the order of the calls: the 24 tickets (5 and 17 are wrong on purpose), then the judge |
| [model-answer.yaml](model-answer.yaml) | Scripted answers for `answer.skein`: an answer and a judgement for each of the six tickets |
| [rule_model.py](rule_model.py) | `RuleModel`, a model that answers from a few words. Bound as `model_fast` and `model_smart` |
| [word_model.py](word_model.py) | `WordModel`, embeddings that count words, for `triage-similar.skein` |
| [memory_vectors.py](memory_vectors.py) | `MemoryVectors`, a small exact `vectors` driver that needs no SQLite extension |
| [past-tickets.jsonl](past-tickets.jsonl) | Past tickets (`id`, `text`, `label`) that `triage-similar.skein` indexes |

## How to use it

[skein.toml](../skein.toml) binds `model.yaml`, `rule_model.py` and `memory_vectors.py`. The others are chosen on the command line:

```console
cd examples/ticket-triage
uv run skein run flows/triage-similar.skein --input tickets=data/tickets-small.csv --driver model=fixtures.word_model:WordModel
```

## Dependencies

The driver contracts `Model` and `Vectors` of [skein-drivers](https://github.com/iRavenIO/skein-drivers).

## Rules here

- These are stand-ins. They do not understand a text, and their numbers say nothing about a real model.
- A `$sequence` of answers follows the order of the calls. Use it only where the calls run one after another; `rule_model.py` exists because `triage-v040.skein` runs passes in parallel.
- For real data, bind `skein_drivers_vectors.sqlite:SqliteVectors`.

## Test

```console
uv run pytest examples/ticket-triage -q
```
