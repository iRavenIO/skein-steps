<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-white.svg">
  <img src="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-ink.svg" alt="Skein" width="168">
</picture>

# skein-steps-jira

Steps for [Skein](https://github.com/iRavenIO/Skein) that read, open, comment on and move the issues of Jira Cloud.

```skein
FLOW: Read an issue

  GIVEN the issue {input.key}
    AS [issue]
  RETURN {issue.summary}
```

```text
$ skein run flows/issue.skein --input key=EX-1 --driver jira=skein_drivers_jira:ScriptedJira
flows/issue.skein  1 line

ok       line 3  the issue {input.key}                                     1.3 s

passed   1 line in 1.3 s
         returned value: "The report is empty on Mondays"
         metrics: driver_calls 1
         see it with: skein show 20261225-054705-40d3
```

This run asks no Jira: `ScriptedJira` is a fake with recorded answers. Without `--driver`, and with your site and a token ([Settings](#settings)), the same flow reads your issue.

## The files of this flow

`skein.toml` names the package and the driver:

```toml
[use]
steps = ["skein-steps-jira"]

[drivers.jira]
use = "skein_drivers_jira:JiraApi"
```

## Install

```console
uv add skein-steps-jira    # or: pip install skein-steps-jira
```

It brings the `jira` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/jira.md)).

## Settings

```yaml
# config/drivers/jira.yaml
base_url: https://your-site.atlassian.net
email: you@example.com
```

The API token of that account comes from the environment: `SKEIN_DRIVERS__JIRA__TOKEN`.

The steps have no settings of their own. These are the settings of the [jira driver](https://github.com/iRavenIO/skein-drivers/blob/main/docs/jira.md), in `config/drivers/jira.yaml`:

| Setting | Default | What it is |
|---|---|---|
| `base_url` | none, needed | the address of the site |
| `email` | empty | the account of the API token; needed with `basic` |
| `token` | none | the API token, from the environment |
| `auth` | `basic` | how the token is sent |
| `timeout` | `30` | seconds without an answer before a request stops |
| `ca_file` | none | a file with the certificates to trust |
| `client_certificate` | none | a certificate for the client |
| `client_key` | none | its key |
| `max_answer_mb` | `64` | the largest answer, in MB |
| `user_agent` | `skein-drivers-jira/<version>` | the name that the service sees |
| `page_size` | `100` | entries in one page of a list |
| `max_pages` | `100` | the most pages of one list |

## The steps

| Step | Line | Safe to repeat |
|---|---|---|
| [`read_issue`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-read_issue.md) | `GIVEN the issue {key}` | yes |
| [`search_issues`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-search_issues.md) | `GIVEN the issues matching {jql}` | yes |
| [`read_comments`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-read_comments.md) | `GIVEN the comments of the issue {key}` | yes |
| [`open_issue`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-open_issue.md) | `THEN the issue {summary} is opened in {project}` | no |
| [`open_issue_as`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-open_issue_as.md) | `THEN the issue {summary} is opened in {project} as {type}` | no |
| [`comment_on_issue`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-comment_on_issue.md) | `THEN {text} is posted as a comment on the issue {key}` | no |
| [`move_issue`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-move_issue.md) | `THEN the issue {key} is moved to {status}` | no |

What each step does:

- `read_issue`: Read an issue of Jira: its common fields as plain values, and everything that Jira gives as a file. Gives `key`, `summary`, `description`, `status`, `type`, `labels`, `assignee`, `file`.
- `search_issues`: Find the issues of Jira that match a search, as a file of JSON lines with the common fields of each. Gives `file`, `count`.
- `read_comments`: Read the comments of an issue of Jira, as a file of JSON lines, the oldest first. Gives `file`, `count`.
- `open_issue`: Open an issue of the type Task in a project of Jira. The doc string is its description, as plain text. Gives `key`, `id`.
- `open_issue_as`: Open an issue of a type that the line names in a project of Jira. The doc string is its description, as plain text. Gives `key`, `id`.
- `comment_on_issue`: Post a comment on an issue of Jira. It is never repeated, because that would post it twice. Gives `id`.
- `move_issue`: Move an issue of Jira to a status, in one transition. An issue that has the status already stays as it is, and `moved` is false. Gives `status`, `moved`.

A flow that a schedule can start again and again. Each new issue gets one comment:

```skein
FLOW: Answer new issues

  GIVEN the issues matching project = {input.project} AND created >= -1d
    AS [found]
  RUN the comment on each of them [Answer]

  SCENARIO OUTLINE: Answer
    THEN Thank you. We look at it within a day. is posted as a comment on the issue {issue.key}
      AS [comment]
      ONCE for the issue {issue.key}

    PER [issue] IN {found.file}
```

What the steps give and refuse: [docs/steps.md](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#skein-steps-jira). What happens when nobody knows whether something arrived: [Send something once](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#send-something-once).

**With another package.** `skein-steps-gitlab` and `skein-steps-github` also have the sentence `THEN the issue {…} is opened in {…}`. In a project that uses one of them too, `WITH [jira]` under the line says that Jira is meant: [The same sentence in two packages](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#the-same-sentence-in-two-packages).

## Limits

- Jira Cloud only.
- A description and a comment are plain text. Pictures, colours and bold are left out when read.
- `move_issue` makes one transition. A transition that asks for more fields needs a step of your own.
- A text from outside inside a JQL search can change what it finds.

## Faults

| What you see | What to do |
|---|---|
| The token is refused | Set `email` and `SKEIN_DRIVERS__JIRA__TOKEN` of the same account. |
| `<key> cannot move from <status> to <status>, only to: ...` | Name one of the statuses in the message. |
| `` open_issue` fails in a project without the type `Task `` | Use `... is opened in {project} as {type}`. |
| `` P052` on `the issue ... is opened in ... `` | Say which service with `WITH [jira]`. |
| A line with `ONCE` fails with `interrupted`, and later runs stop there | Nobody knows whether it arrived. Look in the service. If it did not, run `skein once list`, then `skein once forget <key>`. |

## Test

From a clone of the repository:

```console
uv run pytest packages/jira -q
uv run skein lint packages/jira
```

The tests use the fake of the driver. The package was not run against a real Jira.
