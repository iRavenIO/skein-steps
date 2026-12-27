# `packages`

The step packages. Each folder is a Python package of its own, with its own version, that a Skein project installs by itself.

| Folder | What it gives a project | Drivers |
|---|---|---|
| [data/](data/README.md) | read, count, list, write, join, hash and compare files | `files` |
| [ai/](ai/README.md) | ask, classify, extract, judge, retrieve, screen, forecast, and work with images, video and audio | `model`, `search`, `files`, `speech`; `decide`, `forecast`, `vectors` for some steps |
| [http/](http/README.md) | call any REST API | `http` |
| [email/](email/README.md) | send an email, with or without files | `email` |
| [mcp/](mcp/README.md) | list, read and call the tools of an MCP server | `mcp` |
| [slack/](slack/README.md) | post a message or a reply, upload a file and read a channel of Slack | `slack` |
| [jira/](jira/README.md) | read, find, open, comment on and move the issues of Jira | `jira` |
| [gitlab/](gitlab/README.md) | read, open and comment on the merge requests and issues of GitLab, and start a flow from GitLab CI | `gitlab` |
| [github/](github/README.md) | read, open and comment on the pull requests and issues of GitHub, and start a flow from GitHub Actions | `github` |

Each has the same shape: `src/` (the code), `tests/`, `pyproject.toml` and a `README.md`.

## How to use it

```toml
# skein.toml
[use]
steps = ["skein-steps-data", "skein-steps-ai"]
```

Then bind the drivers the steps need. [examples/](../examples/README.md) holds whole projects.

## Dependencies

- Every package needs the core (`skein-core`) and driver contracts from [skein-drivers](https://github.com/iRavenIO/skein-drivers). None imports another.
- The [examples](../examples/README.md) use `data`, `ai`, `email`, `gitlab` and `slack`.

## Rules

- A step depends on a driver contract, never on a provider's SDK.
- One step per module, registered under `[project.entry-points."skein.steps"]`. A module without a step holds shared code.
- Only steps that many projects would write the same way belong here ([docs/steps.md](../docs/steps.md#what-belongs-in-a-package)).

## Test

From the repository root:

```console
uv sync --all-extras
uv run pytest packages/data -q      # one package
uv run skein lint packages/*
```

To add a step or a package, read [CONTRIBUTING.md](../CONTRIBUTING.md).
