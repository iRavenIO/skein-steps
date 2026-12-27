<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-white.svg">
  <img src="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-ink.svg" alt="Skein" width="168">
</picture>

# skein-steps-mcp

Steps for [Skein](https://github.com/iRavenIO/Skein) that use the tools of a server that speaks the Model Context Protocol (MCP).

```skein
FLOW: The time in a city

  GIVEN the tool get_current_time is read
    """
    timezone: Europe/Paris
    """
    AS [time]
  RETURN {time.text}
```

```text
$ skein run flows/time.skein --driver mcp=fake:fakes/mcp.yaml
flows/time.skein  1 line

ok       line 3  the tool get_current_time is read                         0.9 s

passed   1 line in 0.9 s
         returned value: "14:05"
         metrics: driver_calls 1
         see it with: skein show 20261225-054711-290d
```

This run starts no server: `--driver` puts a fake in its place. Without that option, and with a server ([Settings](#settings)), the same flow calls its tool.

## The files of this flow

`skein.toml` names the package and the driver:

```toml
[use]
steps = ["skein-steps-mcp"]

[drivers.mcp]
use = "skein_drivers_mcp:McpClient"
```

`fakes/mcp.yaml` is what the fake answers:

```yaml
answers:
  call_read:
    text: "14:05"
    data: {}
    content: []
```

## Install

```console
uv add skein-steps-mcp    # or: pip install skein-steps-mcp
```

It brings the `mcp` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/mcp.md)).

## Settings

```yaml
# config/drivers/mcp.yaml
command: uvx
args: [mcp-server-time, --local-timezone, Europe/Berlin]
env: [PATH, HOME]
```

A server with an address has `url` in place of `command`. A second server is a second binding, chosen with a line such as `WITH the notes server [notes]`.

The steps have no settings of their own. These are the settings of the [mcp driver](https://github.com/iRavenIO/skein-drivers/blob/main/docs/mcp.md), in `config/drivers/mcp.yaml`:

| Setting | Default | What it is |
|---|---|---|
| `command` | empty | the command that starts the server |
| `args` | `[]` | its arguments |
| `url` | empty | the address of a server, in place of `command` |
| `env` | `[]` | the variables that the command gets: `NAME` or `NAME:secret` |
| `headers` | none | headers with a secret, from the environment |
| `timeout` | `60` | seconds to wait for one answer |

## The steps

| Step | Line | Safe to repeat |
|---|---|---|
| [`list_tools`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-list_tools.md) | `GIVEN the tools of the server` | yes |
| [`read_tool`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-read_tool.md) | `GIVEN the tool {name} is read` | yes |
| [`call_tool`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-call_tool.md) | `WHEN the tool {name} is called` | no |

What each step does:

- `list_tools`: Give every tool of an MCP server as the server describes it, and the names alone. Gives `tools`, `names`.
- `read_tool`: Call a tool that the MCP server marks as read-only; any other tool is refused. The arguments are the doc string of the line, as JSON or YAML, or a table with one row. Gives `text`, `data`, `file`, `only_in_file`.
- `call_tool`: Call a tool of an MCP server. It is never repeated, because it may change something. The arguments are the doc string of the line, as JSON or YAML, or a table with one row. Gives `text`, `data`, `file`, `only_in_file`.

The arguments of a tool are the doc string of the line, as JSON or YAML, or a table with one row:

```skein
FLOW: Note the time in a city

  GIVEN the tool get_current_time is read
    """
    timezone: Europe/Paris
    """
    AS [time]
  WHEN the tool save_note is called
    | title        | text        |
    | {input.name} | {time.text} |
    AS [note]
  RETURN {note.text}
```

**Use a table for a text from outside**, such as a ticket or an answer of a model. In a doc string the text becomes a part of the JSON or YAML, so it can add an argument. In a table it stays one value.

`read_tool` works only for a tool that the server marks as read-only. What the steps give and refuse: [docs/steps.md](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#skein-steps-mcp).

## Limits

- `text` and `data` are empty when together they are above 64 KiB; `file` has the whole answer.
- `read_tool` trusts the read-only mark of the server. Use it only with a server you trust.
- `call_tool` has no natural key: give `ONCE` a value.

## Faults

| What you see | What to do |
|---|---|
| `the arguments are neither JSON nor YAML: ...` | Fix the doc string, or use a table. |
| `a table of arguments has the names, and then one row of values` | Keep the header and one row. |
| `read_tool` is refused | The server does not mark the tool as read-only. Use `call_tool`. |
| The server does not start | Check `command`, `args` and `env`: the command gets only the variables that `env` names. |
| A line with `ONCE` fails with `interrupted`, and later runs stop there | Nobody knows whether it arrived. Look in the service. If it did not, run `skein once list`, then `skein once forget <key>`. |

## Test

From a clone of the repository:

```console
uv run pytest packages/mcp -q
uv run skein lint packages/mcp
```

The tests use the fake of the driver. The package was not run against a real server.
