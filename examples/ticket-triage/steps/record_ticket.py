"""The step of this project that writes the result of one ticket."""

import json
from typing import Any

from skein import File, Result, then
from steps._areas import area_of


@then(
    "ticket {number} is recorded as {status} for {label}",
    params={
        "number": "The id of the ticket.",
        "status": "What happened to it: replied, escalated or refused.",
        "label": "Its label, or `none`.",
    },
    examples=["THEN ticket {ticket.id} is recorded as replied for {kind.label}"],
    rules={"status": "required|in:replied,escalated,refused"},
    outputs={"file": File},
)
def record_ticket(ctx: Any, number: str, status: str, label: str, text: str = "") -> Result:
    """Write one row about a ticket: id, status, label, area and response (the doc string)."""
    row = {
        "id": number,
        "status": status,
        "label": label,
        "area": area_of(label),
        "response": text.strip(),
    }
    target = ctx.workdir / "row.jsonl"
    target.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
    return Result(0, outputs={"file": File(target)})
