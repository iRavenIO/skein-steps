<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../docs/logo/skein-white.svg">
  <img src="../../docs/logo/skein-ink.svg" alt="Skein" width="168">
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
uv add "skein-steps-gitlab @ git+https://github.com/iRavenIO/skein-steps#subdirectory=packages/gitlab"
```

It brings the `gitlab` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/gitlab.md)), for gitlab.com or an instance of your own.

## Settings

The token comes from the environment: `SKEIN_DRIVERS__GITLAB__TOKEN`. For an instance of your own, write `base_url: https://gitlab.example.com` into `config/drivers/gitlab.yaml`.

## The steps

| Step | Line | Safe to repeat |
|---|---|---|
| [`read_merge_request`](../../wiki/step-read_merge_request.md) | `GIVEN the merge request {id} of {project}` | yes |
| [`read_merge_request_diff`](../../wiki/step-read_merge_request_diff.md) | `GIVEN the diff of the merge request {id} of {project}` | yes |
| [`read_merge_request_pipeline`](../../wiki/step-read_merge_request_pipeline.md) | `GIVEN the pipeline of the merge request {id} of {project}` | yes |
| [`list_open_merge_requests`](../../wiki/step-list_open_merge_requests.md) | `GIVEN the open merge requests of {project}` | yes |
| [`list_merged_merge_requests`](../../wiki/step-list_merged_merge_requests.md) | `GIVEN the merge requests of {project} merged since {time}` | yes |
| [`read_gitlab_file`](../../wiki/step-read_gitlab_file.md) | `GIVEN the file {path} of {project} at {ref}` | yes |
| [`search_gitlab_issues`](../../wiki/step-search_gitlab_issues.md) | `GIVEN the issues of {project} matching {query}` | yes |
| [`comment_on_merge_request`](../../wiki/step-comment_on_merge_request.md) | `THEN {text} is posted as a comment on the merge request {id} of {project}` | no |
| [`open_gitlab_issue`](../../wiki/step-open_gitlab_issue.md) | `THEN the issue {title} is opened in {project}` | no |
| [`open_merge_request`](../../wiki/step-open_merge_request.md) | `THEN a merge request from {branch} is opened in {project} with title {title}` | no |
| [`open_merge_request_into`](../../wiki/step-open_merge_request_into.md) | `THEN a merge request from {branch} into {target} is opened in {project} with title {title}` | no |
| [`merge_request_opened`](../../wiki/step-merge_request_opened.md) | `START when a merge request is opened in {project}` | yes |
| [`merge_request_merged`](../../wiki/step-merge_request_merged.md) | `START when a merge request is merged in {project}` | yes |
| [`pipeline_failed`](../../wiki/step-pipeline_failed.md) | `START when a pipeline fails in {project}` | yes |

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

What the steps give and refuse: [docs/steps.md](../../docs/steps.md#skein-steps-gitlab). What happens when nobody knows whether something arrived: [Send something once](../../docs/steps.md#send-something-once).

**With another package.** `skein-steps-github` and `skein-steps-jira` have some of the same sentences. In a project that uses two of them, `WITH [gitlab]` under the line says that GitLab is meant: [The same sentence in two packages](../../docs/steps.md#the-same-sentence-in-two-packages).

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

When each start step matches, and what it cannot see: [docs/steps.md](../../docs/steps.md#start-from-gitlab-ci).

## Test

```console
uv run pytest packages/gitlab -q
uv run skein lint packages/gitlab
```

The tests use the fake of the driver. The package was not run against a real GitLab.
