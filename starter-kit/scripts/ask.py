"""Ask the retriever, not the model: see which passages it finds for a question, and their scores.

    uv run python scripts/ask.py "How often should I descale my Duo?"
    uv run python scripts/ask.py --keyword "How often should I descale my Duo?"

The first searches by meaning, the second by words. No key and no cost.
"""

import argparse
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so that supportbot is found

from supportbot.config import INDEX_DIR, TOP_K
from supportbot.embedder import LocalEmbedder
from supportbot.index import load_index
from supportbot.retrieval import KeywordRetriever, VectorRetriever


def main() -> None:
    parser = argparse.ArgumentParser(description="Show the passages that the retriever finds.")
    parser.add_argument("question")
    parser.add_argument("--k", type=int, default=TOP_K, help="how many passages to show")
    parser.add_argument("--keyword", action="store_true", help="search by words, not by meaning")
    options = parser.parse_args()

    index = load_index(INDEX_DIR)
    if options.keyword:
        name, retriever = "Keyword search, BM25 scores", KeywordRetriever(index.chunks)
    else:
        name, retriever = "Search by meaning, cosine similarity", VectorRetriever(index, LocalEmbedder())
    passages = retriever.retrieve(options.question, options.k)

    sys.stdout.reconfigure(encoding="utf-8")  # a Windows pipe cannot take every character otherwise
    print(f"{name}: {options.question}")
    for rank, passage in enumerate(passages, start=1):
        print(f"\n{rank}.  {passage.score:.3f}  {passage.id}  {passage.title}")
        print("    " + textwrap.shorten(passage.text, width=150, placeholder=" ..."))
    if not passages:
        print("\nNothing found.")


if __name__ == "__main__":
    main()
