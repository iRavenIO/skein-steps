# `config`

Settings of the driver bindings of this project, kept apart from [skein.toml](../skein.toml). `skein.toml` says which class a binding uses; the files here say how that class is set.

## Contents

| Folder | What it is |
|---|---|
| [drivers/](drivers/README.md) | One YAML file per binding |

## How to use it

```console
cd examples/ticket-triage
uv run skein config model          # settings of `model` and their source; prints nothing while it is a fake
```

## Rules here

No secret goes into a file here. Keys come from the environment.

## Test

The runs in [tests/](../tests/README.md) read these files.
