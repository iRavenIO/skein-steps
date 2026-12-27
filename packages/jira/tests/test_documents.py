"""Tests of the shared code: a text as a document of Jira, and back."""

from __future__ import annotations

from typing import Any

import pytest

from skein_steps_jira.documents import to_document, to_text


def text(words: str, *marks: dict[str, Any]) -> dict[str, Any]:
    return {"type": "text", "text": words, **({"marks": list(marks)} if marks else {})}


def node(kind: str, *content: dict[str, Any], **attrs: Any) -> dict[str, Any]:
    return {"type": kind, "content": list(content), **({"attrs": attrs} if attrs else {})}


def test_a_text_becomes_paragraphs_and_line_breaks() -> None:
    assert to_document("One.\nTwo.\n\n\n  \nThree *is* <plain>.\n") == {
        "type": "doc",
        "version": 1,
        "content": [
            node("paragraph", text("One."), {"type": "hardBreak"}, text("Two.")),
            node("paragraph", text("Three *is* <plain>.")),
        ],
    }


@pytest.mark.parametrize(
    "written", ["One line.", "One.\nTwo.\n\nThree.", "  indented\n    more", "a\r\nb"]
)
def test_a_text_comes_back_as_it_was(written: str) -> None:
    assert to_text(to_document(written)) == written.replace("\r\n", "\n")


@pytest.mark.parametrize("empty", ["", " \n\n "])
def test_an_empty_text_has_no_empty_node(empty: str) -> None:
    assert to_document(empty)["content"] == []  # Jira refuses an empty text in a document


@pytest.mark.parametrize("nothing", [None, "", {}, {"type": "doc", "version": 1, "content": []}])
def test_nothing_is_an_empty_text(nothing: Any) -> None:
    assert to_text(nothing) == ""


def test_a_document_with_every_usual_part_becomes_a_text() -> None:
    link = {"type": "link", "attrs": {"href": "https://example.com/a"}}
    cell = [node("tableCell", node("paragraph", text(words))) for words in ("Mon", "", "0 rows")]
    cell[1] = node("tableCell", node("paragraph"))
    inner = node("bulletList", node("listItem", node("paragraph", text("deeper"))))
    document = node(
        "doc",
        node("heading", text("Steps"), level=2),
        node(
            "orderedList",
            node("listItem", node("paragraph", text("Open "), text("the report", link)), inner),
            node("listItem", node("paragraph", text("Look"))),
        ),
        node("codeBlock", text("a = 1\nb = 2"), language="python"),
        node("table", node("tableRow", *cell)),
        node("panel", node("paragraph", text("Ask "), node("mention", id="1", text="@Mia"))),
        node(
            "paragraph",
            node("inlineCard", url="https://example.com/b"),
            text(" "),
            node("emoji", shortName=":smile:"),
            text(" "),
            node("date", timestamp="1512086400000"),
        ),
        node("mediaSingle", node("media", id="7", type="file")),
        node("taskList", node("taskItem", text("Test it"), state="TODO")),
        node("a new kind of block", node("paragraph", text("still read"))),
    )
    assert to_text(document) == (
        "Steps\n\n"
        "1. Open the report (https://example.com/a)\n   - deeper\n2. Look\n\n"
        "a = 1\nb = 2\n\n"
        "Mon |  | 0 rows\n\n"
        "Ask @Mia\n\n"
        "https://example.com/b :smile: 2017-12-01\n\n"
        "- Test it\n\n"
        "still read"
    )
