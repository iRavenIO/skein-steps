"""A plain text as a document of Jira, and back. Jira keeps a long text as a document:
https://developer.atlassian.com/cloud/jira/platform/apis/document/structure/"""

from __future__ import annotations

from datetime import UTC, datetime
from itertools import groupby
from typing import Any

# What stands between the parts of a node. Any other kind has an empty line there.
BETWEEN = {
    "paragraph": "",
    "heading": "",
    "codeBlock": "",
    "taskItem": "",
    "decisionItem": "",
    "listItem": "\n",
    "table": "\n",
    "tableRow": " | ",
}
LISTS = {"bulletList", "orderedList", "taskList", "decisionList"}


def to_document(text: str) -> dict[str, Any]:
    """Paragraphs where the text has an empty line between them, and its line breaks. The text has
    no markup: `*` stays a star."""
    paragraphs = []
    for written, lines in groupby(text.splitlines(), key=lambda line: bool(line.strip())):
        if written:
            parts: list[dict[str, Any]] = []
            for line in lines:
                parts += [{"type": "hardBreak"}, {"type": "text", "text": line}]
            paragraphs.append({"type": "paragraph", "content": parts[1:]})
    return {"type": "doc", "version": 1, "content": paragraphs}


def to_text(node: Any) -> str:
    """The text of a document or of a part of it. Pictures and colours are left out."""
    if not isinstance(node, dict):
        return node if isinstance(node, str) else ""
    kind, attrs = node.get("type"), node.get("attrs") or {}
    if kind == "text":
        return _linked(node)
    if kind == "hardBreak":
        return "\n"
    if kind == "date":
        return _day(attrs.get("timestamp"))
    if not node.get("content"):  # a mention, a status, an emoji or the card of an address
        return str(attrs.get("text") or attrs.get("shortName") or attrs.get("url") or "")
    parts = [to_text(part) for part in node["content"]]
    if kind in LISTS:
        first = attrs.get("order", 1)
        marks = [f"{first + n}. " if kind == "orderedList" else "- " for n in range(len(parts))]
        return "\n".join(
            mark + part.replace("\n", "\n" + " " * len(mark))
            for mark, part in zip(marks, parts, strict=True)
        )
    if kind != "tableRow":  # an empty cell keeps its place
        parts = [part for part in parts if part]
    return BETWEEN.get(str(kind), "\n\n").join(parts)


def _linked(node: dict[str, Any]) -> str:
    """The words, and the address behind them when they do not show it."""
    words = str(node.get("text") or "")
    for mark in node.get("marks") or []:
        address = (mark.get("attrs") or {}).get("href")
        if mark.get("type") == "link" and address and address != words:
            return f"{words} ({address})"
    return words


def _day(milliseconds: Any) -> str:
    try:
        return datetime.fromtimestamp(int(milliseconds) / 1000, UTC).date().isoformat()
    except (TypeError, ValueError, OverflowError, OSError):
        return ""
