"""What `retrieve` and `retrieve_under` share: the search and the file of passages."""

from __future__ import annotations

from typing import Any

from skein import File, Result

DRIVERS = {"search": ["query"], "files": ["write"]}
OUTPUTS: dict[str, Any] = {"file": File, "sources": list[str], "best": "text"}
DRY_OUTPUTS: dict[str, Any] = {"file": File("passages.md"), "sources": [], "best": ""}
RULES = {"k": "required|int|min:1|max:50"}
PARAMS = {
    "k": "How many passages (1 to 50).",
    "text": "What to look for: a question or a few words.",
    "index": "The `index` of `index_documents`.",
}


def passages(ctx: Any, k: int, text: str, index: File, under: list[str] | None = None) -> Result:
    """The best passages in `passages.md`, and their sources."""
    limit = {} if under is None else {"under": under}
    found = ctx.drivers.search.query(str(index.path.parent), text, k, **limit)
    body = "".join(
        f'<passage source="{passage.source}">\n{passage.text}\n</passage>\n' for passage in found
    )
    target = ctx.workdir / "passages.md"
    ctx.drivers.files.write(str(target), body, "text")
    sources = [passage.source for passage in found]
    return Result(
        0,
        outputs={"file": File(target), "sources": sources, "best": sources[0] if sources else ""},
    )
