"""Index time: cut the articles into chunks, embed every chunk, and save the index.

    uv run python scripts/build_index.py

Run it once, and again when an article or the cut changes. No key, no network and no cost.
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so that supportbot is found

from supportbot.config import HELP_DIR, INDEX_DIR
from supportbot.embedder import LocalEmbedder
from supportbot.index import build_index


def main() -> None:
    start = time.perf_counter()
    meta = build_index(HELP_DIR, INDEX_DIR, LocalEmbedder())
    seconds = time.perf_counter() - start

    print(f"{meta['articles']} articles, cut into {meta['chunks']} chunks")
    print(f"{meta['vector_length']} numbers for each chunk, from {meta['embedding_model']}")
    print(f"{seconds:.1f} seconds, the loading of the model included")
    print(f"Saved in the folder {INDEX_DIR.name}:")
    for path in sorted(INDEX_DIR.iterdir()):
        print(f"  {path.name:<13} {path.stat().st_size / 1024:7.1f} KB")


if __name__ == "__main__":
    main()
