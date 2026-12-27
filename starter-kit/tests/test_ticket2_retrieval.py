"""Ticket 2, find the right chunk: load the articles, cut them, build the index, search it.

Nothing here says where to cut. That is your decision: these tests check what any good cut keeps.
"""

import json

import numpy as np
import pytest
from fakes import FakeEmbedder

from supportbot.config import HELP_DIR, WORLD_DIR
from supportbot.documents import chunk_article, load_articles
from supportbot.index import build_index, load_index
from supportbot.retrieval import KeywordRetriever, VectorRetriever

# A help centre of two short articles, small enough to know every answer by heart.
KETTLE = """---
id: KT-1
title: "Kettle: cleaning"
models: K1, K2
updated: 2026-05-01
---
# Kettle: cleaning

Limescale is the white crust inside a kettle.

## Remove limescale

Boil vinegar in the kettle, then rinse it twice.

## Clean the outside

Wipe the steel with a damp cloth.
"""
TOASTER = """---
id: TS-1
title: "Toaster: crumbs"
models: T1
updated: 2026-06-01
---
# Toaster: crumbs

A full tray smells of smoke.

## Empty the tray

Slide out the crumb tray under the toaster every week.
"""


@pytest.fixture
def small_help(tmp_path):
    folder = tmp_path / "help"
    folder.mkdir()
    (folder / "KT-1.md").write_text(KETTLE, encoding="utf-8")
    (folder / "TS-1.md").write_text(TOASTER, encoding="utf-8")
    return folder


@pytest.fixture
def small_index(small_help, tmp_path):
    build_index(small_help, tmp_path / "index", FakeEmbedder())
    return load_index(tmp_path / "index")


# The articles


def test_an_article_keeps_its_title_models_and_text(small_help):
    kettle, toaster = load_articles(small_help)
    assert (kettle.id, toaster.id) == ("KT-1", "TS-1")
    assert kettle.title == "Kettle: cleaning"
    assert kettle.models == ["K1", "K2"]
    assert "Boil vinegar" in kettle.text
    assert "updated:" not in kettle.text


# The chunks


def test_every_chunk_has_its_own_id_that_leads_back_to_its_article():
    chunks = [chunk for article in load_articles(HELP_DIR) for chunk in chunk_article(article)]
    assert len({chunk.id for chunk in chunks}) == len(chunks)
    assert all(chunk.id.split("#")[0] == chunk.article_id for chunk in chunks)


def test_every_chunk_has_text_and_knows_its_articles_title():
    for article in load_articles(HELP_DIR):
        for chunk in chunk_article(article):
            assert chunk.text.strip(), f"{chunk.id} is empty"
            assert chunk.article_title == article.title


def test_the_evidence_for_every_golden_question_survives_the_cut():
    texts = [" ".join(chunk.text.split()) for a in load_articles(HELP_DIR) for chunk in chunk_article(a)]
    lines = (WORLD_DIR / "golden-questions.jsonl").read_text(encoding="utf-8").splitlines()
    evidence = [piece for line in lines for piece in json.loads(line)["evidence"]]
    assert [piece for piece in evidence if not any(piece in text for text in texts)] == []


# The index


def test_the_index_has_one_vector_for_each_chunk(small_help, tmp_path):
    meta = build_index(small_help, tmp_path / "index", FakeEmbedder())
    index = load_index(tmp_path / "index")
    assert meta["articles"] == 2
    assert meta["chunks"] == len(index.chunks) == len(index.vectors)


def test_the_index_is_the_same_after_it_is_saved_and_loaded(small_help, tmp_path):
    build_index(small_help, tmp_path / "index", FakeEmbedder())
    chunks = [chunk for article in load_articles(small_help) for chunk in chunk_article(article)]
    assert load_index(tmp_path / "index").chunks == chunks


def test_an_index_made_with_another_model_is_refused(small_index):
    another = FakeEmbedder()
    another.name = "another model"
    with pytest.raises(SystemExit, match="Build it again"):
        VectorRetriever(small_index, another)


# The search


def test_the_right_passage_comes_first(small_index):
    retriever = VectorRetriever(small_index, FakeEmbedder())
    best = retriever.retrieve("how do I slide out the crumb tray", k=3)[0]
    assert best.article_id == "TS-1"
    assert "crumb tray" in best.text


def test_a_passage_names_its_article_and_its_section(small_index):
    best = VectorRetriever(small_index, FakeEmbedder()).retrieve("boil vinegar in the kettle", k=1)[0]
    assert best.title.startswith("Kettle: cleaning")


def test_passages_come_best_first_and_no_more_than_k(small_index):
    passages = VectorRetriever(small_index, FakeEmbedder()).retrieve("clean the kettle", k=2)
    assert len(passages) == 2
    assert passages[0].score >= passages[1].score


def test_a_score_is_the_cosine_similarity(small_index):
    embedder = FakeEmbedder()
    best = VectorRetriever(small_index, embedder).retrieve("clean the kettle", k=1)[0]
    row = [chunk.id for chunk in small_index.chunks].index(best.id)
    assert best.score == pytest.approx(np.dot(small_index.vectors[row], embedder.embed_query("clean the kettle")))


def test_keyword_search_finds_shared_words_and_nothing_else(small_index):
    retriever = KeywordRetriever(small_index.chunks)
    assert retriever.retrieve("vinegar", k=3)[0].article_id == "KT-1"
    assert retriever.retrieve("bicycle", k=3) == []
