# `packages/jira/tests`

The tests of [`skein-steps-jira`](../README.md). Each runs a flow in a small project in a temporary folder, with the fake of the `jira` driver. Nothing is sent.

## Contents

| File | What it is |
|---|---|
| [conftest.py](conftest.py) | The project and the fake Jira |
| [test_read_issue.py](test_read_issue.py) | `read_issue` |
| [test_search_issues.py](test_search_issues.py) | `search_issues` |
| [test_read_comments.py](test_read_comments.py) | `read_comments` |
| [test_open_issue.py](test_open_issue.py) | `open_issue`, also with `ONCE` and after a lost answer |
| [test_open_issue_as.py](test_open_issue_as.py) | `open_issue_as` |
| [test_comment_on_issue.py](test_comment_on_issue.py) | `comment_on_issue`, and the flow of the package's README |
| [test_move_issue.py](test_move_issue.py) | `move_issue` |
| [test_documents.py](test_documents.py) | A text as a document of Jira, and back |
| [test_safety.py](test_safety.py) | Each step, and whether it is safe to repeat |

## Rules here

No network and no token. The answers come from `ScriptedJira`, the fake of the driver.

## Test

```console
uv run pytest packages/jira -q
```
