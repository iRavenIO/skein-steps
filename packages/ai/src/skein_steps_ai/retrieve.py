"""`GIVEN the {k:int} passages about {text} from {index:file}`: what the documents say."""

from __future__ import annotations

from typing import Any

from skein import File, Result, given

from skein_steps_ai import searching


@given(
    "the {k:int} passages about {text} from {index:file}",
    params=searching.PARAMS,
    examples=["GIVEN the 3 passages about {ticket.text} from {docs.index}"],
    drivers=searching.DRIVERS,
    rules=searching.RULES,
    outputs=searching.OUTPUTS,
    dry_outputs=searching.DRY_OUTPUTS,
    cache=True,
)
def retrieve(ctx: Any, k: int, text: str, index: File) -> Result:
    """Find the passages of the indexed documents that best match a text. They are written to
    `passages.md`, each as `<passage source="…">…</passage>`, best first; `sources` lists their
    documents in order and `best` is the source of the first (empty when nothing matched)."""
    return searching.passages(ctx, k, text, index)
