"""`GIVEN the issues matching {jql}`: find issues."""

from __future__ import annotations

from typing import Any

from skein import File, Result, given

from skein_steps_jira.issues import FIELDS, common, written


@given(
    "the issues matching {jql}",
    params={"jql": "A search in Jira's query language, JQL."},
    examples=["GIVEN the issues matching project = EX AND status = Done"],
    drivers={"jira": ["search_and_reconsile_issues_using_jql"]},
    rules={"jql": "required"},
    outputs={"file": File, "count": int},
)
def search_issues(ctx: Any, jql: str) -> Result:
    """Find the issues of Jira that match a search, as a file of JSON lines with the common fields
    of each."""
    answer = ctx.drivers.jira.search_and_reconsile_issues_using_jql(jql, fields=FIELDS)
    rows = [common(issue) for issue in answer["issues"]]
    return Result(0, outputs={"file": written(ctx, "issues.jsonl", rows), "count": len(rows)})
