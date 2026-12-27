"""A stand-in for `embed`, for flows/triage-similar.skein without a key: a vector counts the
words of a text. Texts that share words are near. It does not know meaning."""

from __future__ import annotations

import hashlib
import re

from skein_drivers_model import Embeddings, Model

SIZE = 256
COMMON = {"the", "a", "i", "my", "to", "and", "is", "it", "when", "on", "of", "do", "how", "me"}


class WordModel(Model):
    def embed(self, texts: list[str]) -> Embeddings:
        return Embeddings([_vector(text) for text in texts], "words", 0)


def _vector(text: str) -> list[float]:
    vector = [0.0] * SIZE
    for word in re.findall(r"[a-z]+", text.lower()):
        if word not in COMMON:
            vector[int(hashlib.sha256(word.encode()).hexdigest(), 16) % SIZE] += 1.0
    vector[0] += 0.01  # never all zeros
    return vector
