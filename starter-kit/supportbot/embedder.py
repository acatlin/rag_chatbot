"""The embedding model: it turns a text into a list of numbers, so that close meanings get close numbers.

It is a small model, kept in the folder models/. It runs on your own computer: no key, no network, no cost.
"""

from typing import Protocol

import numpy as np

from .config import ROOT


class Embedder(Protocol):
    name: str  # kept with the index, which only works with the model that made it

    def embed_documents(self, texts: list[str]) -> np.ndarray: ...  # one row for each text

    def embed_query(self, text: str) -> np.ndarray: ...  # one row


class LocalEmbedder:
    name = "blink-8M"

    def __init__(self) -> None:
        from model2vec import StaticModel  # here, because the tests do not need it

        self.model = StaticModel.from_pretrained(ROOT / "models" / self.name)

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        return to_length_one(self.model.encode(texts))

    def embed_query(self, text: str) -> np.ndarray:
        return to_length_one(self.model.encode(text))


def to_length_one(vectors: np.ndarray) -> np.ndarray:
    """Keep the direction and set the length to 1, so that only the direction is ever compared."""
    lengths = np.linalg.norm(vectors, axis=-1, keepdims=True)
    return vectors / np.maximum(lengths, 1e-9)  # a text with no known word has length 0
