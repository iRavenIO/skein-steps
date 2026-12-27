<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-white.svg">
  <img src="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-ink.svg" alt="Skein" width="168">
</picture>

# skein-steps-example

The template for a new step package, which `scripts/new.py package <name>` copies.

```skein
FLOW: Give a text back

  THEN echo hello
    AS [said]
  RETURN {said.text}
```

```text
$ skein run flows/echo.skein
flows/echo.skein  1 line

ok       line 3  echo hello                                                2.2 s
         echo

passed   1 line in 2.2 s
         returned value: "hello"
         see it with: skein show 20261225-054722-9de6
```

## The files of this flow

`skein.toml` names the package:

```toml
[use]
steps = ["skein-steps-example"]
```

## Install

The template is never installed. A published package made from it is installed with:

```console
uv add skein-steps-example    # or: pip install skein-steps-example
```

## Settings

None. The step needs no driver.

## The steps

| Step | Line |
|---|---|
| [`echo`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-echo.md) | `THEN echo {text}` |

Every step here is safe to repeat.

## Limits

The step only gives its text back.

## Faults

The line is not found when `skein.toml` does not list the package under `[use]`.

## Make it yours

1. Replace the example step with yours. `uv run python scripts/new.py step <package> <step>` adds one more, with its test.
2. Write here what the package is for: one sentence, the smallest flow of your step and its files. `uv run python scripts/readme.py packages/<package>` runs the flow and writes its output.
3. Add the drivers that your steps need to `dependencies` in `pyproject.toml`, and say above how they are set.
4. Replace the text of Limits and Faults with what your steps cannot do and what goes wrong.
5. Follow [CONTRIBUTING.md](https://github.com/iRavenIO/skein-steps/blob/main/CONTRIBUTING.md) for the pattern, the fields, the tests and the wiki page, which `uv run skein docs packages/* --out wiki/` writes.
6. Delete this section.

## Test

From a clone of the repository:

```console
uv run pytest templates -q
uv run skein lint templates/*
```
