<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../docs/logo/skein-white.svg">
  <img src="../../docs/logo/skein-ink.svg" alt="Skein" width="168">
</picture>

# skein-steps-github

Steps for [Skein](https://github.com/iRavenIO/Skein) that read, open and comment on the pull requests and issues of GitHub, and start a flow from GitHub Actions.

```skein
FLOW: Read a pull request

  GIVEN the pull request {input.id} of {input.repo}
    AS [pr]
  RETURN {pr.title}
```

```text
$ skein run flows/read.skein --input id=1347 --input repo=octocat/Hello-World --driver github=skein_drivers_github:ScriptedGitHub
flows/read.skein  1 line

ok       line 3  the pull request {input.id} of {input.repo}               1.8 s

passed   1 line in 1.8 s
         returned value: "Amazing new feature"
         metrics: driver_calls 1
         see it with: skein show 20261225-054645-7907
```

This run asks no GitHub: `ScriptedGitHub` is a fake with recorded answers. Without `--driver`, and with a token ([Settings](#settings)), the same flow reads your pull request.

## The files of this flow

`skein.toml` names the package and the driver:

```toml
[use]
steps = ["skein-steps-github"]

[drivers.github]
use = "skein_drivers_github:GitHubApi"
```

## Install

```console
uv add "skein-steps-github @ git+https://github.com/iRavenIO/skein-steps#subdirectory=packages/github"
```

It brings the `github` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/github.md)).

## Settings

The token comes from the environment: `SKEIN_DRIVERS__GITHUB__TOKEN`. In a workflow it can be the `GITHUB_TOKEN`. A GitHub App and GitHub Enterprise Server: [the page of the driver](https://github.com/iRavenIO/skein-drivers/blob/main/docs/github.md).

## The steps

| Step | Line | Safe to repeat |
|---|---|---|
| [`read_pull_request`](../../wiki/step-read_pull_request.md) | `GIVEN the pull request {id} of {repo}` | yes |
| [`read_pull_request_diff`](../../wiki/step-read_pull_request_diff.md) | `GIVEN the diff of the pull request {id} of {repo}` | yes |
| [`read_pull_request_checks`](../../wiki/step-read_pull_request_checks.md) | `GIVEN the checks of the pull request {id} of {repo}` | yes |
| [`list_open_pull_requests`](../../wiki/step-list_open_pull_requests.md) | `GIVEN the open pull requests of {repo}` | yes |
| [`list_merged_pull_requests`](../../wiki/step-list_merged_pull_requests.md) | `GIVEN the pull requests of {repo} merged since {time}` | yes |
| [`read_github_file`](../../wiki/step-read_github_file.md) | `GIVEN the file {path} of {repo} at {ref}` | yes |
| [`search_github_issues`](../../wiki/step-search_github_issues.md) | `GIVEN the issues of {repo} matching {query}` | yes |
| [`comment_on_pull_request`](../../wiki/step-comment_on_pull_request.md) | `THEN {text} is posted as a comment on the pull request {id} of {repo}` | no |
| [`open_github_issue`](../../wiki/step-open_github_issue.md) | `THEN the issue {title} is opened in {repo}` | no |
| [`open_pull_request`](../../wiki/step-open_pull_request.md) | `THEN a pull request from {branch} is opened in {repo} with title {title}` | no |
| [`open_pull_request_into`](../../wiki/step-open_pull_request_into.md) | `THEN a pull request from {branch} into {target} is opened in {repo} with title {title}` | no |
| [`pull_request_opened`](../../wiki/step-pull_request_opened.md) | `START when a pull request is opened in {repo}` | yes |
| [`pull_request_merged`](../../wiki/step-pull_request_merged.md) | `START when a pull request is merged in {repo}` | yes |
| [`workflow_run_failed`](../../wiki/step-workflow_run_failed.md) | `START when a workflow run fails in {repo}` | yes |

A flow that a schedule can start again and again. Each merged pull request gets one comment:

```skein
FLOW: Thank for every merge

  GIVEN the pull requests of {input.repo} merged since {input.since}
    AS [merged]
  RUN the comment on each of them [Thank]

  SCENARIO OUTLINE: Thank
    THEN Thank you, {pr.author}. is posted as a comment on the pull request {pr.number} of {input.repo}
      AS [comment]
      ONCE for the pull request {pr.id}

    PER [pr] IN {merged.items}
```

What the steps give and refuse: [docs/steps.md](../../docs/steps.md#skein-steps-github). What happens when nobody knows whether something arrived: [Send something once](../../docs/steps.md#send-something-once).

**With another package.** `skein-steps-gitlab` and `skein-steps-jira` have some of the same sentences. In a project that uses two of them, `WITH [github]` under the line says that GitHub is meant: [The same sentence in two packages](../../docs/steps.md#the-same-sentence-in-two-packages).

## Start a flow from GitHub Actions

The start steps read what GitHub Actions says about the event. Copy this table to `skein.toml`; it names the variables of GitHub Actions:

```toml
[inputs.env]
event = "GITHUB_EVENT_NAME"
event_path = "GITHUB_EVENT_PATH"
```

The workflow must run for the event:

```yaml
on:
  pull_request:
    types: [opened, closed]        # closed: for "is merged"
  workflow_run:
    workflows: [tests]             # the workflow to watch
    types: [completed]
```

When each start step matches: [docs/steps.md](../../docs/steps.md#start-from-github-actions).

## Test

```console
uv run pytest packages/github -q
uv run skein lint packages/github
```

The tests use the fake of the driver. The package was not run against a real GitHub.
