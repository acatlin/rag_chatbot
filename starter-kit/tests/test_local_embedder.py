"""The real embedding model. These tests load it, so they are skipped unless you ask for them.

    uv run pytest -m slow
"""

import numpy as np
import pytest

from supportbot.embedder import LocalEmbedder

pytestmark = pytest.mark.slow


def test_vectors_have_length_one_and_documents_and_queries_match():
    embedder = LocalEmbedder()
    texts = ["Descale the machine every two months.", "The grinder makes no sound."]
    rows = embedder.embed_documents(texts)
    assert np.allclose(np.linalg.norm(rows, axis=1), 1)
    assert np.allclose(embedder.embed_query(texts[0]), rows[0], atol=1e-5)


def test_a_question_is_closer_to_its_answer_than_to_another_text():
    embedder = LocalEmbedder()
    rows = embedder.embed_documents(["Clean the milk pipe to stop the bad smell.", "Parcels arrive in four days."])
    milk, parcels = rows @ embedder.embed_query("Why does my milk frother stink?")
    assert milk > parcels
