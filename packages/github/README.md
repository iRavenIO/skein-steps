<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-white.svg">
  <img src="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-ink.svg" alt="Skein" width="168">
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
uv add skein-steps-github    # or: pip install skein-steps-github
```

It brings the `github` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/github.md)).

## Settings

The token comes from the environment: `SKEIN_DRIVERS__GITHUB__TOKEN`. In a workflow it can be the `GITHUB_TOKEN`. A GitHub App and GitHub Enterprise Server: [the page of the driver](https://github.com/iRavenIO/skein-drivers/blob/main/docs/github.md).

The steps have no settings of their own. These are the settings of the [github driver](https://github.com/iRavenIO/skein-drivers/blob/main/docs/github.md), in `config/drivers/github.yaml`:

| Setting | Default | What it is |
|---|---|---|
| `base_url` | `https://api.github.com` | the address of the API; GitHub Enterprise Server: `https://<host>/api/v3` |
| `token` | none | the secret, from the environment |
| `auth` | `bearer` | `bearer`, `app`, `basic` or `none` |
| `app_id` | empty | with `app`: the client id or app id |
| `installation_id` | `0` | with `app`: the installation |
| `private_key` | none | with `app`: the PEM text, from the environment |
| `api_version` | `2026-03-10` | the version of the API to ask for |
| `timeout` | `30` | seconds without an answer before a request stops |
| `ca_file` | none | a file with the certificates to trust |
| `client_certificate` | none | a certificate for the client |
| `client_key` | none | its key |
| `max_answer_mb` | `64` | the largest answer, in MB |
| `user_agent` | `skein-drivers-github/<version>` | the name that the service sees |
| `page_size` | `100` | entries in one page of a list |
| `max_pages` | `100` | the most pages of one list |

## The steps

| Step | Line | Safe to repeat |
|---|---|---|
| [`read_pull_request`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-read_pull_request.md) | `GIVEN the pull request {id} of {repo}` | yes |
| [`read_pull_request_diff`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-read_pull_request_diff.md) | `GIVEN the diff of the pull request {id} of {repo}` | yes |
| [`read_pull_request_checks`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-read_pull_request_checks.md) | `GIVEN the checks of the pull request {id} of {repo}` | yes |
| [`list_open_pull_requests`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-list_open_pull_requests.md) | `GIVEN the open pull requests of {repo}` | yes |
| [`list_merged_pull_requests`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-list_merged_pull_requests.md) | `GIVEN the pull requests of {repo} merged since {time}` | yes |
| [`read_github_file`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-read_github_file.md) | `GIVEN the file {path} of {repo} at {ref}` | yes |
| [`search_github_issues`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-search_github_issues.md) | `GIVEN the issues of {repo} matching {query}` | yes |
| [`comment_on_pull_request`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-comment_on_pull_request.md) | `THEN {text} is posted as a comment on the pull request {id} of {repo}` | no |
| [`open_github_issue`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-open_github_issue.md) | `THEN the issue {title} is opened in {repo}` | no |
| [`open_pull_request`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-open_pull_request.md) | `THEN a pull request from {branch} is opened in {repo} with title {title}` | no |
| [`open_pull_request_into`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-open_pull_request_into.md) | `THEN a pull request from {branch} into {target} is opened in {repo} with title {title}` | no |
| [`pull_request_opened`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-pull_request_opened.md) | `START when a pull request is opened in {repo}` | yes |
| [`pull_request_merged`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-pull_request_merged.md) | `START when a pull request is merged in {repo}` | yes |
| [`workflow_run_failed`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-workflow_run_failed.md) | `START when a workflow run fails in {repo}` | yes |

What each step does:

- `read_pull_request`: Read a pull request of GitHub: its common fields as plain values, and everything that GitHub gives as a file. Gives `id`, `number`, `title`, `description`, `state`, `draft`, `author`, `source_branch`, `target_branch`, `labels`, `sha`, `merged_at`, `url`, `file`.
- `read_pull_request_diff`: Read the changes of a pull request of GitHub, as a file in the form of `git diff`. `left_out` names the files whose changes GitHub does not give: too large, or not a text. Gives `file`, `count`, `left_out`.
- `read_pull_request_checks`: Read the checks of the last commit of a pull request of GitHub. `status` is `failure`, `pending`, `success`, or `none` without checks; `passed` is true only for `success`. Gives `status`, `passed`, `failed`, `file`, `count`.
- `list_open_pull_requests`: List the open pull requests of a repository of GitHub, as a file of JSON lines with the common fields of each. Gives `file`, `count`.
- `list_merged_pull_requests`: List the pull requests of a repository of GitHub that were merged at a time or later, the oldest first: as a file of JSON lines, and as a list without the descriptions. Gives `file`, `items`, `count`.
- `read_github_file`: Read a file from a repository of GitHub, byte for byte. Gives `file`.
- `search_github_issues`: Find the issues of a repository of GitHub, as a file of JSON lines with the common fields of each. `complete` is false when GitHub did not give all of them. Gives `file`, `count`, `complete`.
- `comment_on_pull_request`: Post a comment on a pull request of GitHub. It is never repeated, because that would post it twice. Gives `id`.
- `open_github_issue`: Open an issue in a repository of GitHub. The doc string is its description, in Markdown. Gives `id`, `number`, `url`.
- `open_pull_request`: Open a pull request of GitHub into the default branch of the repository. The doc string is its description, in Markdown. Gives `id`, `number`, `url`.
- `open_pull_request_into`: Open a pull request of GitHub into a branch that the line names. The doc string is its description, in Markdown. Gives `id`, `number`, `url`.
- `pull_request_opened`: Match a workflow of GitHub Actions that runs because a pull request of the repository was opened, and not because it was changed. Gives `number`.
- `pull_request_merged`: Match a workflow of GitHub Actions that runs because a pull request of the repository was merged. One that was closed without a merge does not count. Gives `number`.
- `workflow_run_failed`: Match a workflow of GitHub Actions that runs because a run of another workflow of the repository failed. Gives `id`, `name`, `url`.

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

What the steps give and refuse: [docs/steps.md](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#skein-steps-github). What happens when nobody knows whether something arrived: [Send something once](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#send-something-once).

**With another package.** `skein-steps-gitlab` and `skein-steps-jira` have some of the same sentences. In a project that uses two of them, `WITH [github]` under the line says that GitHub is meant: [The same sentence in two packages](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#the-same-sentence-in-two-packages).

## Limits

- All outputs of a line may have 1 MiB: some 2000 pull requests in `items`.
- A pull request with 3000 changed files or more fails `read_pull_request_diff`.
- The checks do not include commit statuses.
- `search_github_issues` gives at most 1000 issues; `complete` is false when there are more.
- `read_github_file` reads files up to 100 MB.

## Faults

| What you see | What to do |
|---|---|
| The token is refused | Set `SKEIN_DRIVERS__GITHUB__TOKEN` to a token with access to the repository. |
| `<path> is no file in <repo> at <ref>` | Name a file, not a folder or a submodule. |
| `<value> is no time: ...` | Write a date or a time in ISO 8601. |
| A start step skips the run | The reason says what did not match. Check `[inputs.env]` and the `on:` of the workflow. |
| `P052` | Another package has the same sentence: add `WITH [github]`. |
| A line with `ONCE` fails with `interrupted`, and later runs stop there | Nobody knows whether it arrived. Look in the service. If it did not, run `skein once list`, then `skein once forget <key>`. |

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

When each start step matches: [docs/steps.md](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#start-from-github-actions).

## Test

From a clone of the repository:

```console
uv run pytest packages/github -q
uv run skein lint packages/github
```

The tests use the fake of the driver. The package was not run against a real GitHub.
