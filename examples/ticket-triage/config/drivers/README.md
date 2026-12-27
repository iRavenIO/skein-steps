# `config/drivers`

One YAML file per driver binding. The file name is the name of the binding in [skein.toml](../../skein.toml).

## Contents

| File | What it is |
|---|---|
| [model.yaml](model.yaml) | Settings for a real model. All commented out, because the default binding is a fake, which takes no settings |
| [model_fast.yaml](model_fast.yaml) | The model name of `model_fast`. Here `rules-fast`, a name for the log of the rule model |
| [model_smart.yaml](model_smart.yaml) | The model name of `model_smart`, which takes everything else from `model_fast` (`extends`) |

## How to use it

To use OpenAI for `model`: remove the `#` in `model.yaml`, set a model name, then:

```console
cd examples/ticket-triage
export SKEIN_DRIVERS__MODEL__API_KEY=...
uv run skein run flows/triage-small.skein --driver model=skein_drivers_model.openai:OpenAIModel
```

This command calls a paid service.

## Rules here

- `api_key` is a secret. It comes only from the environment.
- There is no default model name.

## Test

```console
uv run pytest examples/ticket-triage -q
```

## Not finished

No run on a real model was made in this repository.
