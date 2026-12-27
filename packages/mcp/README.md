<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../docs/logo/skein-white.svg">
  <img src="../../docs/logo/skein-ink.svg" alt="Skein" width="168">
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
uv add "skein-steps-mcp @ git+https://github.com/iRavenIO/skein-steps#subdirectory=packages/mcp"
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

## The steps

| Step | Line | Safe to repeat |
|---|---|---|
| [`list_tools`](../../wiki/step-list_tools.md) | `GIVEN the tools of the server` | yes |
| [`read_tool`](../../wiki/step-read_tool.md) | `GIVEN the tool {name} is read` | yes |
| [`call_tool`](../../wiki/step-call_tool.md) | `WHEN the tool {name} is called` | no |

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

`read_tool` works only for a tool that the server marks as read-only. What the steps give and refuse: [docs/steps.md](../../docs/steps.md#skein-steps-mcp).

## Test

```console
uv run pytest packages/mcp -q
uv run skein lint packages/mcp
```

The tests use the fake of the driver. The package was not run against a real server.
