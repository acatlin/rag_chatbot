"""Stand-ins for the model, the embedding model and the retriever: no key, no network, no download.

The fake replies are made of the Anthropic library's own parts, so they have the shape of real ones.
"""

import inspect
import zlib

import numpy as np
from anthropic.resources.messages import Messages
from anthropic.types import CitationsSearchResultLocation, Message, TextBlock, ThinkingBlock, Usage

from supportbot.config import MODEL
from supportbot.retrieval import Passage, words


def said(text: str, *cited: Passage) -> TextBlock:
    """A piece of the answer, with a citation for each passage that it rests on."""
    citations = [
        CitationsSearchResultLocation(
            type="search_result_location",
            source=passage.id,
            title=passage.title,
            cited_text=passage.text,
            search_result_index=0,
            start_block_index=0,
            end_block_index=1,
        )
        for passage in cited
    ]
    return TextBlock(type="text", text=text, citations=citations or None)


def reply(*blocks: TextBlock, stop_reason: str = "end_turn") -> Message:
    """A whole reply. It begins with a thinking block, as real replies often do."""
    return Message(
        id="msg_fake",
        type="message",
        role="assistant",
        model=MODEL,
        content=[ThinkingBlock(type="thinking", thinking="", signature="fake"), *blocks],
        stop_reason=stop_reason,
        usage=Usage(input_tokens=2000, output_tokens=100),
    )


class FakeClient:
    """Gives the replies it was made with, one for each request, and keeps every request."""

    def __init__(self, *replies: Message) -> None:
        self.replies = list(replies)
        self.requests = []
        self.messages = self  # so that client.messages.create(...) works

    def create(self, **request) -> Message:
        # A setting that the real library does not know is an error here too.
        inspect.signature(Messages.create).bind(None, **request)
        self.requests.append(request)
        return self.replies.pop(0)


class FakeRetriever:
    """Finds the passages it was made with, whatever the question, and keeps every question."""

    def __init__(self, *passages: Passage) -> None:
        self.passages = list(passages)
        self.questions = []

    def retrieve(self, question: str, k: int) -> list[Passage]:
        self.questions.append(question)
        return self.passages[:k]


class FakeEmbedder:
    """Counts words and knows nothing of meaning: texts that share words get close vectors."""

    name = "fake"

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        return np.array([self.embed_query(text) for text in texts])

    def embed_query(self, text: str) -> np.ndarray:
        vector = np.zeros(1000)
        for word in words(text):
            vector[zlib.crc32(word.encode()) % 1000] += 1
        return vector / max(np.linalg.norm(vector), 1e-9)
