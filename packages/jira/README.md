<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../docs/logo/skein-white.svg">
  <img src="../../docs/logo/skein-ink.svg" alt="Skein" width="168">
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
uv add "skein-steps-jira @ git+https://github.com/iRavenIO/skein-steps#subdirectory=packages/jira"
```

It brings the `jira` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/jira.md)).

## Settings

```yaml
# config/drivers/jira.yaml
base_url: https://your-site.atlassian.net
email: you@example.com
```

The API token of that account comes from the environment: `SKEIN_DRIVERS__JIRA__TOKEN`.

## The steps

| Step | Line | Safe to repeat |
|---|---|---|
| [`read_issue`](../../wiki/step-read_issue.md) | `GIVEN the issue {key}` | yes |
| [`search_issues`](../../wiki/step-search_issues.md) | `GIVEN the issues matching {jql}` | yes |
| [`read_comments`](../../wiki/step-read_comments.md) | `GIVEN the comments of the issue {key}` | yes |
| [`open_issue`](../../wiki/step-open_issue.md) | `THEN the issue {summary} is opened in {project}` | no |
| [`open_issue_as`](../../wiki/step-open_issue_as.md) | `THEN the issue {summary} is opened in {project} as {type}` | no |
| [`comment_on_issue`](../../wiki/step-comment_on_issue.md) | `THEN {text} is posted as a comment on the issue {key}` | no |
| [`move_issue`](../../wiki/step-move_issue.md) | `THEN the issue {key} is moved to {status}` | no |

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

What the steps give and refuse: [docs/steps.md](../../docs/steps.md#skein-steps-jira). What happens when nobody knows whether something arrived: [Send something once](../../docs/steps.md#send-something-once).

**With another package.** `skein-steps-gitlab` and `skein-steps-github` also have the sentence `THEN the issue {…} is opened in {…}`. In a project that uses one of them too, `WITH [jira]` under the line says that Jira is meant: [The same sentence in two packages](../../docs/steps.md#the-same-sentence-in-two-packages).

## Test

```console
uv run pytest packages/jira -q
uv run skein lint packages/jira
```

The tests use the fake of the driver. The package was not run against a real Jira.
