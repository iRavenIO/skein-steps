"""The step of this project that sums up a run for a person."""

from collections import Counter
from typing import Any

from skein import File, Result, then
from steps._areas import AREAS


@then(
    "a report on {rows:file} is written",
    params={"rows": "The rows of `record_ticket`."},
    examples=["THEN a report on {rows.file} is written"],
    drivers={"files": ["rows"]},
    outputs={"file": File},
)
def report_tickets(ctx: Any, rows: File) -> Result:
    """Write a short Markdown report: tickets per status, and per area."""
    listed = list(ctx.drivers.files.rows(str(rows.path)))
    status = Counter(row["status"] for row in listed)
    areas = Counter(row["area"] for row in listed)
    lines = [
        "# Tickets",
        "",
        *(f"- {name}: {number}" for name, number in sorted(status.items())),
        "",
        "## Per area",
        "",
        *(f"- {name}: {areas[name]}" for name in sorted(set(AREAS.values()))),
    ]
    target = ctx.workdir / "report.md"
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return Result(0, outputs={"file": File(target)})
