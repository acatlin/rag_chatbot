"""The index: every chunk and its embedding, made once and kept in three files, two of which you can open and read.

chunks.jsonl holds the chunks, vectors.npy their embeddings in the same order, meta.json the counts.

Ticket 2 builds this file. The names, the fields and the signatures are fixed: the retriever, the
scripts and the tests use them.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .documents import Chunk
from .embedder import Embedder


@dataclass(frozen=True)
class Index:
    chunks: list[Chunk]
    vectors: np.ndarray  # one row for each chunk
    embedding_model: str  # the model that made them


def searchable_text(chunk: Chunk) -> str:
    """The text of a chunk that a question is compared with, for both kinds of search.

    In:  a Chunk.
    Out: the words to embed. The model reads and cites chunk.text whatever this returns.

    What goes in is a decision of the ticket: the chunk's text alone, or its heading and its
    article's title as well. A section seldom names the product it is about.
    """
    raise NotImplementedError("Ticket 2: choose the text that is searched")


def build_index(help_dir: Path, index_dir: Path, embedder: Embedder) -> dict:
    """Load the articles, cut them, embed every chunk, and save the three files.

    In:  the folder of articles, the folder to write to (make it if it is not there), an embedder.
    Out: what meta.json holds: "articles" and "chunks" (how many), "vector_length",
         "embedding_model" (the embedder's name) and "built_at".

    Embed all the chunks in one call to embedder.embed_documents().
    """
    raise NotImplementedError("Ticket 2: build the index")


def load_index(index_dir: Path) -> Index:
    """Read the three files back.

    Out: an Index that holds the same chunks, in the same order, as when it was saved.

    When the folder is not there, stop with SystemExit and name the command that builds it:
    uv run python scripts/build_index.py
    """
    raise NotImplementedError("Ticket 2: load the index")
