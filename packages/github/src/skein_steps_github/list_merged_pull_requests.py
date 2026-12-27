"""`GIVEN the pull requests of {repo} merged since {time}`: list what is new."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from skein import File, Result, given

from skein_steps_github.values import REPO, REPO_RULE, names, pull_request, written

PAGE = 100  # the largest page of GitHub


@given(
    "the pull requests of {repo} merged since {time}",
    params={
        "repo": REPO,
        "time": "A date or a time as in ISO 8601, in UTC when it names no zone.",
    },
    examples=["GIVEN the pull requests of octo/hello merged since 2026-12-01"],
    drivers={"github": ["pulls_list"]},
    rules={"repo": REPO_RULE},
    outputs={"file": File, "items": list, "count": int},
)
def list_merged_pull_requests(ctx: Any, repo: str, time: str) -> Result:
    """List the pull requests of a repository of GitHub that were merged at a time or later, the
    oldest first: as a file of JSON lines, and as a list without the descriptions."""
    try:
        since = _moment(time.strip())
    except ValueError:
        return Result.fail(f"{time!r} is no time: write it as 2026-12-01 or 2026-12-01T09:30:00Z")
    found = _merged(ctx.drivers.github, repo, since)
    rows = [pull_request(answer) for answer in found]
    items = [{name: row[name] for name in row if name != "description"} for row in rows]
    file = written(ctx, "pull_requests.jsonl", rows)
    return Result(0, outputs={"file": file, "items": items, "count": len(rows)})


def _merged(github: Any, repo: str, since: datetime) -> list[dict[str, Any]]:
    """GitHub cannot list by the time of the merge, and its search finds a new merge only after a
    while. So this reads the closed ones, the last changed first, until one is older."""
    found: dict[int, dict[str, Any]] = {}  # by number: one can move to the next page meanwhile
    page = 1
    while True:
        answers = github.pulls_list(
            *names(repo), state="closed", sort="updated", direction="desc", per_page=PAGE, page=page
        )
        for answer in answers:
            if answer.get("merged_at") and _moment(answer["merged_at"]) >= since:
                found[answer["number"]] = answer
        if len(answers) < PAGE or _moment(answers[-1]["updated_at"]) < since:
            return sorted(found.values(), key=lambda answer: _moment(answer["merged_at"]))
        page += 1


def _moment(time: str) -> datetime:
    at = datetime.fromisoformat(time)
    return at.astimezone(UTC) if at.tzinfo else at.replace(tzinfo=UTC)
