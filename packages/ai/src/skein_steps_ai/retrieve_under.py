"""`GIVEN the {k:int} passages about {text} under {under} from {index:file}`: what the documents
of a folder say."""

from __future__ import annotations

from typing import Any

from skein import File, Result, given

from skein_steps_ai import searching


@given(
    "the {k:int} passages about {text} under {under} from {index:file}",
    params={
        **searching.PARAMS,
        "under": "The start of the path of a document, such as `docs/billing/`, or several "
        "with commas.",
    },
    examples=["GIVEN the 3 passages about {ticket.text} under docs/{ticket.team}/ from {d.index}"],
    drivers=searching.DRIVERS,
    rules=searching.RULES,
    outputs=searching.OUTPUTS,
    dry_outputs=searching.DRY_OUTPUTS,
    cache=True,
)
def retrieve_under(ctx: Any, k: int, text: str, under: str, index: File) -> Result:
    """Find the passages that best match a text, as `retrieve` does, among the documents whose
    path starts with `under`. When there are none, `file` is empty and `best` is empty."""
    folders = [folder.strip() for folder in under.split(",") if folder.strip()]
    if not folders:
        return Result.fail("the line names no folder after `under`")
    return searching.passages(ctx, k, text, index, folders)
