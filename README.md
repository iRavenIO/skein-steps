<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/logo/skein-white.svg">
  <img src="docs/logo/skein-ink.svg" alt="Skein" width="168">
</picture>

# skein-steps

Step packages for [Skein](https://github.com/iRavenIO/Skein): a step is one line of a flow, written in one Python file.

```skein
FLOW: Count the tickets

  WHEN the rows of data/tickets.csv are counted
    AS [tickets]
  RETURN {tickets.count}
```

```text
$ skein run flows/count.skein
flows/count.skein  1 line

ok       line 3  the rows of data/tickets.csv are counted                  1.1 s
         [files] files

passed   1 line in 1.1 s
         returned value: 3
         metrics: driver_calls 1, files_rows_read 3
         see it with: skein show 20261225-054610-3cfa
```

## The files of this flow

`skein.toml` names the package of the step, and the driver that reads the file:

```toml
[use]
steps = ["skein-steps-data"]

[drivers.files]
use = "skein_drivers_files:LocalFiles"
```

`data/tickets.csv` has the rows:

```text
id,text
1,The app closes when I open a photo
2,I was charged twice in May
3,How do I change the language?
```

## Install

The first release on PyPI is being prepared. Until it is there, write the address behind the name, as in `uv add "skein-steps-data @ git+https://github.com/iRavenIO/skein-steps#subdirectory=packages/data"`.

Add the packages that your flow uses to your project:

```console
uv add skein-steps-data    # or: pip install skein-steps-data
```

A package brings the core and its drivers. The drivers are in [skein-drivers](https://github.com/iRavenIO/skein-drivers).

## The packages

| Package | Steps | Needs |
|---|---|---|
| [`skein-steps-data`](packages/data/README.md) | read rows, read a document, count rows, list files, write rows, compare with labelled data; index files, join files, hash chunks | the `files` driver |
| [`skein-steps-ai`](packages/ai/README.md) | ask, classify, extract, judge, classify each row of a file or of a part of one, ask about a file, index documents, retrieve passages, screen text, find similar items, forecast, describe images, take frames from a video, transcribe, speak | the drivers of the steps you use: `model`, `search`, `files`, `speech`, `decide`, `forecast`, `vectors` |
| [`skein-steps-http`](packages/http/README.md) | read an address of any REST API; send with POST, PUT, PATCH and DELETE | the `http` driver |
| [`skein-steps-email`](packages/email/README.md) | send an email, with or without files | the `email` driver |
| [`skein-steps-mcp`](packages/mcp/README.md) | list, read and call the tools of an MCP server | the `mcp` driver |
| [`skein-steps-slack`](packages/slack/README.md) | post a message or a reply, upload a file and read a channel of Slack | the `slack` driver |
| [`skein-steps-jira`](packages/jira/README.md) | read, find, open, comment on and move the issues of Jira | the `jira` driver |
| [`skein-steps-gitlab`](packages/gitlab/README.md) | read, open and comment on the merge requests and issues of GitLab, and start a flow from GitLab CI | the `gitlab` driver |
| [`skein-steps-github`](packages/github/README.md) | read, open and comment on the pull requests and issues of GitHub, and start a flow from GitHub Actions | the `github` driver |

Every step on one page: [STEPS.md](STEPS.md). One page for each step: [wiki/](wiki/Home.md). The rules, and what a step refuses: [docs/steps.md](docs/steps.md).

Questions that people ask, with the answer first: [docs/questions.md](docs/questions.md).

These packages hold only steps that many projects would write the same way. The logic of one problem (when to escalate, what makes an answer valid) is a step in that project's own `steps/` folder: [docs/steps.md · What belongs in a package](docs/steps.md#what-belongs-in-a-package).

## Examples

Whole projects to try, on fakes and without a key:

- [examples/ticket-triage](examples/ticket-triage/README.md): label and answer tickets; also with a model of OpenAI.
- [examples/support-desk](examples/support-desk/README.md): answer tickets by email, open issues and tell the team, nothing twice.
- [examples/review-merged](examples/review-merged/README.md): review what was merged, on a schedule.
- [examples/forecast](examples/forecast/README.md): forecast with a model that runs beside the flow.

## Work on this repository

```console
uv sync --all-extras
make check                                  # style, types, tests without network, skein lint, wiki, STEPS.md
uv run python scripts/steps_md.py           # rewrite STEPS.md after a step changes
```

Adding a step: [CONTRIBUTING.md](CONTRIBUTING.md). What each folder holds: [docs/layout.md](docs/layout.md).

## Status

Version 0.5.1. See [CHANGELOG.md](CHANGELOG.md).

- `skein-steps-data` and `skein-steps-ai` are at 0.4.3. The seven packages for a service are at 0.1.2.
- Every package needs version 0.9.0 of the core, and the ones for GitHub and GitLab 0.9.2. The examples `support-desk` and `review-merged` need Core 0.10.0. `make check` runs `skein lint`, which checks every package against the core's interface 1.
- The steps are tested with fakes. No package for a service was run against the real one.
- `classify_at`, `screen_text_at` and `judge_with_evidence` were also run once on a real model, with the `AnthropicModel` driver.

## License

Apache 2.0
