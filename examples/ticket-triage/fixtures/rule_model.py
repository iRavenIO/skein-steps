"""A stand-in for a model, for flows/triage-v040.skein without a key. It answers from a few
words of the prompt, so its answers do not depend on the order of the calls: the flow runs
several passes at the same time. It does not understand a text."""

from __future__ import annotations

import json
import re
from typing import Any

from skein import Settings, setting
from skein_drivers_model import Completion, Model

WORDS = {"bug": ("stops", "crash"), "billing": ("charge", "invoice"), "question": ("how do i",)}


class RuleModel(Model):
    class Config(Settings):
        model: str = setting(doc="A name for the log: config/drivers/<binding>.yaml.")

    config: Config

    def structured(
        self,
        prompt: str,
        schema: dict[str, Any],
        system: str = "",
        name: str = "result",
        max_tokens: int | None = None,
        images: list[str] | None = None,
    ) -> Completion:
        data = {"classification": _label, "answer": _answer, "judgement": _judge}[name](prompt)
        if self.log is not None:
            self.log.info("the model answered", model=self.config.model, question=name)
        return Completion(json.dumps(data), data, self.config.model, 0, 0, "stop")


def _inside(tag: str, prompt: str) -> str:
    found = re.search(f"<{tag}>(.*?)</{tag}>", prompt, re.DOTALL)
    return found.group(1) if found else ""


def _label(prompt: str) -> dict[str, Any]:
    text = _inside("text", prompt).lower()
    points = {label: sum(w in text for w in words) for label, words in WORDS.items()}
    best = max(points, key=lambda label: points[label])
    sure = 0.9 if points[best] else 0.4
    rest = (1 - sure) / (len(points) - 1)
    listed = [{"label": n, "probability": sure if n == best else rest} for n in points]
    return {"label": best, "reason": "Its words.", "probabilities": listed}


def _answer(prompt: str) -> dict[str, Any]:
    """The first passage, word for word."""
    found = re.search(r'<passage source="([^"]*)"[^>]*>(.*?)(?:</|<\\/)', prompt, re.DOTALL)
    source, text = (found.group(1), found.group(2)) if found else ("none", "I do not know.")
    body = " ".join(line for line in text.splitlines() if line and not line.startswith("#"))
    return {"answer": body.strip(), "page": source}


def _judge(prompt: str) -> dict[str, Any]:
    """Every sentence of the answer must stand in the evidence."""
    evidence = " ".join(_inside("evidence", prompt).split())
    claims = re.findall(r"[^.]+\.", _inside("answer", prompt))
    issues = [
        {"claim": claim.strip(), "problem": "It is not in the passages."}
        for claim in claims
        if claim.strip() not in evidence
    ]
    good = 1 - len(issues) / max(1, len(claims))
    return {"passed": not issues, "score": good, "reason": "Compared.", "issues": issues}
