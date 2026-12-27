# `config/drivers`

One file per binding of [skein.toml](../../skein.toml), with its settings. A secret never stands here: it comes from the environment.

| File | What it names |
|---|---|
| [model.yaml](model.yaml) | the model that checks an answer |
| [model_fast.yaml](model_fast.yaml) | the model that labels a ticket |
| [model_smart.yaml](model_smart.yaml) | the model that writes an answer |

The names are for the log of the stand-in. For a real service, write the names of its models.
