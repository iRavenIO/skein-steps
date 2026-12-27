"""`GIVEN the issues of {project} matching {query}`: find issues."""

from __future__ import annotations

from typing import Any

from skein import File, Result, given

from skein_steps_gitlab.values import PROJECT, issue, written


@given(
    "the issues of {project} matching {query}",
    params={"project": PROJECT, "query": "Words that the title or the description has."},
    examples=["GIVEN the issues of my-group/my-project matching empty report"],
    drivers={"gitlab": ["get_projects_issues"]},
    rules={"project": "required", "query": "required"},
    outputs={"file": File, "count": int},
)
def search_gitlab_issues(ctx: Any, project: str, query: str) -> Result:
    """Find the issues of a project of GitLab by words, open and closed ones, as a file of JSON
    lines with the common fields of each."""
    rows = [
        issue(answer) for answer in ctx.drivers.gitlab.get_projects_issues(project, search=query)
    ]
    return Result(0, outputs={"file": written(ctx, "issues.jsonl", rows), "count": len(rows)})
