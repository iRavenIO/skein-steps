"""`WHEN the model is shown {document:file}`: a long document in, a long answer out."""

from __future__ import annotations

from typing import Any

from skein import File, Result, When

from skein_steps_ai.prompts import DATA_RULE, tag

SYSTEM = (
    "You answer questions about a document. Follow the instruction of the user and use "
    f"the document. {DATA_RULE}"
)


class AskFile(When):
    """Ask a model about a text file; the instruction is the doc string of the line, and the
    answer is a file (the way to give or get more than 64 KiB of text)."""

    pattern = "the model is shown {document:file}"
    params = {"document": "The text file to give to the model. The instruction is the doc string."}
    examples = ["WHEN the model is shown data/report.md"]
    drivers = {"files": ["read", "write"], "model": ["complete"]}
    outputs = {"answer": File, "characters": int}
    dry_outputs = {"answer": File("answer.md"), "characters": 0}
    cache = True
    SYSTEM = SYSTEM

    def run(self, ctx: Any, document: File, text: str = "") -> Result:
        if not text.strip():
            return Result.fail("the line needs an instruction: write it as a doc string")
        content = ctx.drivers.files.read(str(document.path), "text")
        prompt = f"{tag('instruction', text)}\n{tag('document', content)}"
        answer = ctx.drivers.model.complete(prompt, system=self.SYSTEM)
        target = ctx.workdir / "answer.md"
        ctx.drivers.files.write(str(target), answer.text, "text")
        return Result(0, outputs={"answer": File(target), "characters": len(answer.text)})
