# `skein_steps_gitlab`

The importable code of the package [`skein-steps-gitlab`](../../README.md).

## Contents

| File | What it is |
|---|---|
| [read_merge_request.py](read_merge_request.py) | Step `GIVEN the merge request {id} of {project}` |
| [read_merge_request_diff.py](read_merge_request_diff.py) | Step `GIVEN the diff of the merge request {id} of {project}` |
| [read_merge_request_pipeline.py](read_merge_request_pipeline.py) | Step `GIVEN the pipeline of the merge request {id} of {project}` |
| [list_open_merge_requests.py](list_open_merge_requests.py) | Step `GIVEN the open merge requests of {project}` |
| [list_merged_merge_requests.py](list_merged_merge_requests.py) | Step `GIVEN the merge requests of {project} merged since {time}` |
| [read_gitlab_file.py](read_gitlab_file.py) | Step `GIVEN the file {path} of {project} at {ref}` |
| [search_gitlab_issues.py](search_gitlab_issues.py) | Step `GIVEN the issues of {project} matching {query}` |
| [comment_on_merge_request.py](comment_on_merge_request.py) | Step `THEN {text} is posted as a comment on the merge request {id} of {project}` |
| [open_gitlab_issue.py](open_gitlab_issue.py) | Step `THEN the issue {title} is opened in {project}` |
| [open_merge_request.py](open_merge_request.py) | Step `THEN a merge request from {branch} is opened in {project} with title {title}` |
| [open_merge_request_into.py](open_merge_request_into.py) | The same, `… from {branch} into {target} …` |
| [merge_request_opened.py](merge_request_opened.py) | Step `START when a merge request is opened in {project}` |
| [merge_request_merged.py](merge_request_merged.py) | Step `START when a merge request is merged in {project}` |
| [pipeline_failed.py](pipeline_failed.py) | Step `START when a pipeline fails in {project}` |
| [values.py](values.py) | Shared code: the common fields, files of JSON lines, and a text without commands |
| [opening.py](opening.py) | Shared code: the natural key, the texts of the catalog, and the call that opens a merge request |
| [\_\_init\_\_.py](__init__.py) | The package, its `SKEIN_INTERFACE` and its version |
| [py.typed](py.typed) | Says that the package ships type hints |

## Dependencies

`skein-core` and the contract `GitLab` of `skein-drivers-gitlab`.

## Rules here

- One step per module, registered in [pyproject.toml](../../pyproject.toml) under `[project.entry-points."skein.steps"]`.
- Every text that goes into a comment or a description passes `without_commands`.
- After a call that changed something, a step makes no other call, so an error always means that the change is in doubt or did not happen.
- A start step reads only the inputs of the run.

## Test

```console
uv run pytest packages/gitlab -q
uv run skein lint packages/gitlab
```
