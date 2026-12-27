# `skein_steps_jira`

The importable code of the package [`skein-steps-jira`](../../README.md).

## Contents

| File | What it is |
|---|---|
| [read_issue.py](read_issue.py) | Step `GIVEN the issue {key}` |
| [search_issues.py](search_issues.py) | Step `GIVEN the issues matching {jql}` |
| [read_comments.py](read_comments.py) | Step `GIVEN the comments of the issue {key}` |
| [open_issue.py](open_issue.py) | Step `THEN the issue {summary} is opened in {project}` |
| [open_issue_as.py](open_issue_as.py) | The same, `… as {type}` |
| [comment_on_issue.py](comment_on_issue.py) | Step `THEN {text} is posted as a comment on the issue {key}` |
| [move_issue.py](move_issue.py) | Step `THEN the issue {key} is moved to {status}` |
| [documents.py](documents.py) | Shared code: a text as a document of Jira, and back |
| [issues.py](issues.py) | Shared code: the common fields of an issue, and files of JSON lines |
| [opening.py](opening.py) | Shared code: the natural key, the texts of the catalog, and the call that opens an issue |
| [\_\_init\_\_.py](__init__.py) | The package, its `SKEIN_INTERFACE` and its version |
| [py.typed](py.typed) | Says that the package ships type hints |

## Dependencies

`skein-core` and the contract `Jira` of `skein-drivers-jira`.

## Rules here

- One step per module, registered in [pyproject.toml](../../pyproject.toml) under `[project.entry-points."skein.steps"]`.
- A flow sees plain text. Only `documents.py` knows the documents of Jira.
- After a call that changed something, a step makes no other call, so an error always means that the change is in doubt or did not happen.

## Test

```console
uv run pytest packages/jira -q
uv run skein lint packages/jira
```
