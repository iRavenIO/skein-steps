# `skein_steps_github`

The importable code of the package [`skein-steps-github`](../../README.md).

## Contents

| File | What it is |
|---|---|
| [read_pull_request.py](read_pull_request.py) | Step `GIVEN the pull request {id} of {repo}` |
| [read_pull_request_diff.py](read_pull_request_diff.py) | Step `GIVEN the diff of the pull request {id} of {repo}` |
| [read_pull_request_checks.py](read_pull_request_checks.py) | Step `GIVEN the checks of the pull request {id} of {repo}` |
| [list_open_pull_requests.py](list_open_pull_requests.py) | Step `GIVEN the open pull requests of {repo}` |
| [list_merged_pull_requests.py](list_merged_pull_requests.py) | Step `GIVEN the pull requests of {repo} merged since {time}` |
| [read_github_file.py](read_github_file.py) | Step `GIVEN the file {path} of {repo} at {ref}` |
| [search_github_issues.py](search_github_issues.py) | Step `GIVEN the issues of {repo} matching {query}` |
| [comment_on_pull_request.py](comment_on_pull_request.py) | Step `THEN {text} is posted as a comment on the pull request {id} of {repo}` |
| [open_github_issue.py](open_github_issue.py) | Step `THEN the issue {title} is opened in {repo}` |
| [open_pull_request.py](open_pull_request.py) | Step `THEN a pull request from {branch} is opened in {repo} with title {title}` |
| [open_pull_request_into.py](open_pull_request_into.py) | The same, `… from {branch} into {target} …` |
| [pull_request_opened.py](pull_request_opened.py) | Step `START when a pull request is opened in {repo}` |
| [pull_request_merged.py](pull_request_merged.py) | Step `START when a pull request is merged in {repo}` |
| [workflow_run_failed.py](workflow_run_failed.py) | Step `START when a workflow run fails in {repo}` |
| [values.py](values.py) | Shared code: the common fields, and files of JSON lines |
| [events.py](events.py) | Shared code: the event that GitHub Actions writes to a file |
| [opening.py](opening.py) | Shared code: the natural key, the texts of the catalog, and the call that opens a pull request |
| [\_\_init\_\_.py](__init__.py) | The package, its `SKEIN_INTERFACE` and its version |
| [py.typed](py.typed) | Says that the package ships type hints |

## Dependencies

`skein-core` and the contract `GitHub` of `skein-drivers-github`.

## Rules here

- One step per module, registered in [pyproject.toml](../../pyproject.toml) under `[project.entry-points."skein.steps"]`.
- After a call that changed something, a step makes no other call, so an error always means that the change is in doubt or did not happen.
- A start step reads only the inputs of the run, and the file of the event that one of them names.

## Test

```console
uv run pytest packages/github -q
uv run skein lint packages/github
```
