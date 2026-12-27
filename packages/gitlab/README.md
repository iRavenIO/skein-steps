<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-white.svg">
  <img src="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-ink.svg" alt="Skein" width="168">
</picture>

# skein-steps-gitlab

Steps for [Skein](https://github.com/iRavenIO/Skein) that read, open and comment on the merge requests and issues of GitLab, and start a flow from GitLab CI.

```skein
FLOW: Read a merge request

  GIVEN the merge request {input.id} of {input.project}
    AS [mr]
  RETURN {mr.description}
```

```text
$ skein run flows/read.skein --input id=1 --input project=my-group/my-project --driver gitlab=skein_drivers_gitlab:ScriptedGitLab
flows/read.skein  1 line

ok       line 3  the merge request {input.id} of {input.project}           2.7 s

passed   1 line in 2.7 s
         returned value: "fixed login page css paddings"
         metrics: driver_calls 1
         see it with: skein show 20261225-054652-991d
```

This run asks no GitLab: `ScriptedGitLab` is a fake with recorded answers. Without `--driver`, and with a token ([Settings](#settings)), the same flow reads your merge request.

## The files of this flow

`skein.toml` names the package and the driver:

```toml
[use]
steps = ["skein-steps-gitlab"]

[drivers.gitlab]
use = "skein_drivers_gitlab:GitLabApi"
```

## Install

```console
uv add skein-steps-gitlab    # or: pip install skein-steps-gitlab
```

It brings the `gitlab` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/gitlab.md)), for gitlab.com or an instance of your own.

## Settings

The token comes from the environment: `SKEIN_DRIVERS__GITLAB__TOKEN`. For an instance of your own, write `base_url: https://gitlab.example.com` into `config/drivers/gitlab.yaml`.

The steps have no settings of their own. These are the settings of the [gitlab driver](https://github.com/iRavenIO/skein-drivers/blob/main/docs/gitlab.md), in `config/drivers/gitlab.yaml`:

| Setting | Default | What it is |
|---|---|---|
| `base_url` | `https://gitlab.com` | the address of the instance |
| `token` | none | the secret, from the environment |
| `auth` | `bearer` | how the token is sent |
| `timeout` | `30` | seconds without an answer before a request stops |
| `ca_file` | none | a file with the certificates to trust |
| `client_certificate` | none | a certificate for the client |
| `client_key` | none | its key |
| `max_answer_mb` | `64` | the largest answer, in MB |
| `user_agent` | `skein-drivers-gitlab/<version>` | the name that the service sees |
| `page_size` | `100` | entries in one page of a list |
| `max_pages` | `100` | the most pages of one list |

## The steps

| Step | Line | Safe to repeat |
|---|---|---|
| [`read_merge_request`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-read_merge_request.md) | `GIVEN the merge request {id} of {project}` | yes |
| [`read_merge_request_diff`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-read_merge_request_diff.md) | `GIVEN the diff of the merge request {id} of {project}` | yes |
| [`read_merge_request_pipeline`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-read_merge_request_pipeline.md) | `GIVEN the pipeline of the merge request {id} of {project}` | yes |
| [`list_open_merge_requests`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-list_open_merge_requests.md) | `GIVEN the open merge requests of {project}` | yes |
| [`list_merged_merge_requests`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-list_merged_merge_requests.md) | `GIVEN the merge requests of {project} merged since {time}` | yes |
| [`read_gitlab_file`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-read_gitlab_file.md) | `GIVEN the file {path} of {project} at {ref}` | yes |
| [`search_gitlab_issues`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-search_gitlab_issues.md) | `GIVEN the issues of {project} matching {query}` | yes |
| [`comment_on_merge_request`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-comment_on_merge_request.md) | `THEN {text} is posted as a comment on the merge request {id} of {project}` | no |
| [`open_gitlab_issue`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-open_gitlab_issue.md) | `THEN the issue {title} is opened in {project}` | no |
| [`open_merge_request`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-open_merge_request.md) | `THEN a merge request from {branch} is opened in {project} with title {title}` | no |
| [`open_merge_request_into`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-open_merge_request_into.md) | `THEN a merge request from {branch} into {target} is opened in {project} with title {title}` | no |
| [`merge_request_opened`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-merge_request_opened.md) | `START when a merge request is opened in {project}` | yes |
| [`merge_request_merged`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-merge_request_merged.md) | `START when a merge request is merged in {project}` | yes |
| [`pipeline_failed`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-pipeline_failed.md) | `START when a pipeline fails in {project}` | yes |

What each step does:

- `read_merge_request`: Read a merge request of GitLab: its common fields as plain values, and everything that GitLab gives as a file. Gives `id`, `iid`, `title`, `description`, `state`, `draft`, `author`, `source_branch`, `target_branch`, `labels`, `sha`, `merged_at`, `url`, `file`.
- `read_merge_request_diff`: Read the changes of a merge request of GitLab, as a file in the form of `git diff`. `left_out` names the files whose changes GitLab does not give, because they are too large. Gives `file`, `count`, `left_out`.
- `read_merge_request_pipeline`: Read the newest pipeline of a merge request of GitLab. Without one the status is `none`, and `passed` is false. Gives `id`, `status`, `passed`, `url`.
- `list_open_merge_requests`: List the open merge requests of a project of GitLab, as a file of JSON lines with the common fields of each. Gives `file`, `count`.
- `list_merged_merge_requests`: List the merge requests of a project of GitLab that were merged at a time or later, the oldest first: as a file of JSON lines, and as a list without the descriptions. Gives `file`, `items`, `count`.
- `read_gitlab_file`: Read a file from a repository of GitLab, byte for byte. Gives `file`.
- `search_gitlab_issues`: Find the issues of a project of GitLab by words, open and closed ones, as a file of JSON lines with the common fields of each. Gives `file`, `count`.
- `comment_on_merge_request`: Post a comment on a merge request of GitLab. It is never repeated, because that would post it twice. Gives `id`.
- `open_gitlab_issue`: Open an issue in a project of GitLab. The doc string is its description, in Markdown. Gives `id`, `iid`, `url`.
- `open_merge_request`: Open a merge request of GitLab into the default branch of the project. The doc string is its description, in Markdown. Gives `id`, `iid`, `url`.
- `open_merge_request_into`: Open a merge request of GitLab into a branch that the line names. The doc string is its description, in Markdown. Gives `id`, `iid`, `url`.
- `merge_request_opened`: Match a pipeline of GitLab CI for a merge request of the project. GitLab starts one when the merge request is opened and again after each push to it, and does not say which it is. Gives `iid`.
- `merge_request_merged`: Match a pipeline of GitLab CI for the merge commit of a merge request of the project. The commit must have the message that GitLab writes by itself. Gives `iid`.
- `pipeline_failed`: Match a failed pipeline of the project. GitLab CI has no variable for that, so the job sets `pipeline_status` to `failed` itself and runs with `when: on_failure`. Gives `id`, `url`.

A flow that a schedule can start again and again. Each merged merge request gets one comment:

```skein
FLOW: Thank for every merge

  GIVEN the merge requests of {input.project} merged since {input.since}
    AS [merged]
  RUN the comment on each of them [Thank]

  SCENARIO OUTLINE: Thank
    THEN Thank you, {mr.author}. is posted as a comment on the merge request {mr.iid} of {input.project}
      AS [comment]
      ONCE for the merge request {mr.id}

    PER [mr] IN {merged.items}
```

What the steps give and refuse: [docs/steps.md](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#skein-steps-gitlab). What happens when nobody knows whether something arrived: [Send something once](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#send-something-once).

**With another package.** `skein-steps-github` and `skein-steps-jira` have some of the same sentences. In a project that uses two of them, `WITH [gitlab]` under the line says that GitLab is meant: [The same sentence in two packages](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#the-same-sentence-in-two-packages).

## Limits

- All outputs of a line may have 1 MiB: some 2000 merge requests in `items`.
- `left_out` of the diff names the files whose changes GitLab does not give because they are too large.
- `merge_request_merged` knows a merge by the usual message of its commit. It does not see a fast-forward merge or a message template of your own.
- `merge_request_opened` also matches each later push to the merge request.

## Faults

| What you see | What to do |
|---|---|
| The token is refused | Set `SKEIN_DRIVERS__GITLAB__TOKEN` to a token with access to the project. |
| `` <project> has no default branch: name the target with `into` `` | Write `from <branch> into <target>`. |
| `<value> is no time: ...` | Write a date or a time in ISO 8601. |
| A start step skips the run | The reason says which variable did not match. Check `[inputs.env]`. |
| `P052` | Another package has the same sentence: add `WITH [gitlab]`. |
| A line with `ONCE` fails with `interrupted`, and later runs stop there | Nobody knows whether it arrived. Look in the service. If it did not, run `skein once list`, then `skein once forget <key>`. |

## Start a flow from GitLab CI

The start steps read what GitLab CI says about the pipeline. Copy this table to `skein.toml`; it names the variables of GitLab CI:

```toml
[inputs.env]
event = "CI_PIPELINE_SOURCE"
event_project = "CI_PROJECT_PATH"
merge_request_project = "CI_MERGE_REQUEST_PROJECT_PATH"
merge_request_iid = "CI_MERGE_REQUEST_IID"
commit_branch = "CI_COMMIT_BRANCH"
commit_message = "CI_COMMIT_MESSAGE"
pipeline_id = "CI_PIPELINE_ID"
pipeline_url = "CI_PIPELINE_URL"
pipeline_status = "SKEIN_PIPELINE_STATUS"
```

The last one is not a variable of GitLab. The job that reports a failure sets it:

```yaml
report-failure:
  stage: .post
  when: on_failure
  variables:
    SKEIN_PIPELINE_STATUS: failed
  script:
    - skein run flows/report-failure.skein
```

When each start step matches, and what it cannot see: [docs/steps.md](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#start-from-gitlab-ci).

## Test

From a clone of the repository:

```console
uv run pytest packages/gitlab -q
uv run skein lint packages/gitlab
```

The tests use the fake of the driver. The package was not run against a real GitLab.
