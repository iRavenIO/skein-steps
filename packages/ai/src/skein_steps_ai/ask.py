"""`WHEN the model is asked {prompt}`: a plain question to a model."""

from __future__ import annotations

from typing import Any

from skein import Result, When

from skein_steps_ai.prompts import DATA_RULE, MAX_ANSWER_BYTES

SYSTEM = f"You are a helpful assistant. Answer clearly and briefly. {DATA_RULE}"


class Ask(When):
    """Ask a model a question and give its answer as text (up to 64 KiB)."""

    pattern = "the model is asked {prompt}"
    params = {"prompt": "The question or instruction for the model."}
    examples = ["WHEN the model is asked What is a good name for a cat?"]
    drivers = {"model": ["complete"]}
    outputs = {"answer": str}
    dry_outputs = {"answer": ""}
    cache = True
    SYSTEM = SYSTEM

    def run(self, ctx: Any, prompt: str) -> Result:
        answer = ctx.drivers.model.complete(prompt, system=self.SYSTEM)
        size = len(answer.text.encode("utf-8"))
        if size > MAX_ANSWER_BYTES:
            return Result.fail(
                f"the answer is {len(answer.text)} characters; use ask_file for long answers"
            )
        return Result(0, outputs={"answer": answer.text})
