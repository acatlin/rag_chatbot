"""The retriever: given a question, it hands back the passages that the model should read.

This is the seam. Anything with a retrieve() method like the one below can take its place.

Ticket 2 builds VectorRetriever. Everything else here is ready and fixed: Passage, Retriever,
to_passage(), and keyword search, which "scripts/ask.py --keyword" uses for comparison.
"""

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Protocol

from .documents import Chunk
from .embedder import Embedder
from .index import Index, searchable_text


# In this module every passage is a chunk with a score. In the next, some will come from a graph,
# which is why what a retriever hands back is not called a chunk.
@dataclass(frozen=True)
class Passage:
    id: str  # the chunk's id, such as HC-301#2
    title: str  # the article's title and the section's heading
    text: str
    score: float = 0.0  # higher is closer; what the number means depends on the retriever

    @property
    def article_id(self) -> str:
        return self.id.split("#")[0]


class Retriever(Protocol):
    def retrieve(self, question: str, k: int) -> list[Passage]: ...  # at most k, best first


def to_passage(chunk: Chunk, score: float) -> Passage:
    return Passage(chunk.id, f"{chunk.article_title}: {chunk.heading}", chunk.text, score)


class VectorRetriever:
    """Search by meaning: the chunks whose embeddings point most nearly the way the question's does."""

    def __init__(self, index: Index, embedder: Embedder) -> None:
        """Ticket 2. Keep the index and the embedder, once it is sure that they belong together.

        When index.embedding_model is not embedder.name, stop with SystemExit and these words in the
        message: "Build it again: uv run python scripts/build_index.py". The numbers of two models
        mean different things, and comparing them gives nonsense without an error.
        """
        raise NotImplementedError("Ticket 2: keep the index and the embedder")

    def retrieve(self, question: str, k: int) -> list[Passage]:
        """Ticket 2. The k passages that are closest to the question, best first.

        The score is the dot product of the question's embedding and the chunk's. Both have length 1,
        so that is the cosine similarity: 1 is the closest. to_passage() makes each passage.
        """
        raise NotImplementedError("Ticket 2: search by meaning")


class KeywordRetriever:
    """Keyword search, to compare with search by meaning. The scores are BM25, the usual formula.

    A chunk scores for each word it shares with the question: more for a word that few chunks have,
    more when the word comes up often in the chunk, and less when the chunk is long.
    """

    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        self.word_counts = [Counter(words(searchable_text(chunk))) for chunk in chunks]
        self.chunks_with = Counter(word for counts in self.word_counts for word in counts)
        self.average_length = sum(counts.total() for counts in self.word_counts) / len(chunks)

    def score(self, question_words: set[str], counts: Counter) -> float:
        total = 0.0
        length = counts.total() / self.average_length
        for word in question_words & counts.keys():
            n = self.chunks_with[word]
            rarity = math.log(1 + (len(self.chunks) - n + 0.5) / (n + 0.5))
            total += rarity * counts[word] * 2.5 / (counts[word] + 1.5 * (0.25 + 0.75 * length))
        return total

    def retrieve(self, question: str, k: int) -> list[Passage]:
        asked = set(words(question))
        scored = [(self.score(asked, counts), chunk) for counts, chunk in zip(self.word_counts, self.chunks)]
        scored.sort(key=lambda pair: -pair[0])
        return [to_passage(chunk, score) for score, chunk in scored[:k] if score > 0]


# Left out of keyword search. An article seldom says "I" or "my", so they would count as rare finds.
SMALL_WORDS = set(
    "a an and are as at be by can do does for from how i in is it my of on or that the this to "
    "what when which with you your".split()
)


def words(text: str) -> list[str]:
    """Lower-case words. Codes and part numbers, such as e07, qf-1 and d-3.6, stay in one piece."""
    found = re.findall(r"[a-z0-9]+(?:[-.][a-z0-9]+)*", text.lower())
    return [word for word in found if word not in SMALL_WORDS]
