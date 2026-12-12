"""`GIVEN the {k:int} passages about {text} from {index:file}`: what the documents say."""

from __future__ import annotations

from typing import Any

from skein import File, Result, given


@given(
    "the {k:int} passages about {text} from {index:file}",
    params={
        "k": "How many passages (1 to 50).",
        "text": "What to look for: a question or a few words.",
        "index": "The `index` of `index_documents`.",
    },
    examples=["GIVEN the 3 passages about {ticket.text} from {docs.index}"],
    drivers={"search": ["query"], "files": ["write"]},
    rules={"k": "required|int|min:1|max:50"},
    outputs={"file": File, "sources": list[str], "best": "text"},
    dry_outputs={"file": File("passages.md"), "sources": [], "best": ""},
    cache=True,
)
def retrieve(ctx: Any, k: int, text: str, index: File) -> Result:
    """Find the passages of the indexed documents that best match a text. They are written to
    `passages.md`, each as `<passage source="…">…</passage>`, best first; `sources` lists their
    documents in order and `best` is the source of the first (empty when nothing matched)."""
    found = ctx.drivers.search.query(str(index.path.parent), text, k)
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
