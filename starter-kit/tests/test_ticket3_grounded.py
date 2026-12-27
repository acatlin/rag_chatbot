"""Ticket 3, answer from sources or say so: passages go in with the question, citations come out."""

import json
import re

import app
from fakes import FakeClient, FakeRetriever, reply, said

from supportbot.config import SUPPORT_ADDRESS, TOP_K
from supportbot.core import answer
from supportbot.prompts import SYSTEM_PROMPT
from supportbot.retrieval import Passage

DESCALE = Passage("KT-1#2", "Kettle: Remove limescale", "Boil vinegar in the kettle, then rinse it twice.", 0.81)
OUTSIDE = Passage("KT-1#3", "Kettle: Clean the outside", "Wipe the steel with a damp cloth.", 0.42)


def ask(client, retriever, question="How do I descale it?", history=()):
    return answer(question, list(history), client=client, retriever=retriever)


# What goes to the model


def test_each_passage_goes_in_as_a_search_result_that_can_be_cited():
    client = FakeClient(reply(said("Use vinegar.", DESCALE)))
    ask(client, FakeRetriever(DESCALE, OUTSIDE))
    first, second, _ = client.requests[0]["messages"][-1]["content"]
    assert first == {
        "type": "search_result",
        "source": "KT-1#2",
        "title": "Kettle: Remove limescale",
        "content": [{"type": "text", "text": "Boil vinegar in the kettle, then rinse it twice."}],
        "citations": {"enabled": True},
    }
    assert second["source"] == "KT-1#3"


def test_the_question_comes_after_the_passages():
    client = FakeClient(reply(said("Use vinegar.", DESCALE)))
    ask(client, FakeRetriever(DESCALE), "How do I descale it?")
    assert client.requests[0]["messages"][-1]["content"][-1] == {"type": "text", "text": "How do I descale it?"}


def test_the_retriever_gets_the_question_and_returns_top_k_passages():
    many = [Passage(f"KT-1#{n}", "Kettle", f"Fact {n}.") for n in range(TOP_K + 5)]
    client, retriever = FakeClient(reply(said("Yes."))), FakeRetriever(*many)
    result = ask(client, retriever, "How do I descale it?")
    assert retriever.questions == ["How do I descale it?"]
    assert result.passages == many[:TOP_K]


def test_the_model_is_told_when_nothing_was_found():
    client = FakeClient(reply(said(f"I do not know. Please write to {SUPPORT_ADDRESS}.")))
    ask(client, FakeRetriever(), "Do you repair cars?")
    assert client.requests[0]["messages"][-1]["content"] == [
        {"type": "text", "text": "No results found."},
        {"type": "text", "text": "Do you repair cars?"},
    ]


def test_passages_of_earlier_turns_are_not_sent_again():
    client = FakeClient(reply(said("Use vinegar.", DESCALE)), reply(said("Twice.", DESCALE)))
    first = ask(client, FakeRetriever(DESCALE))
    history = [
        {"role": "user", "content": "How do I descale it?"},
        {"role": "assistant", "content": first.text},
    ]
    ask(client, FakeRetriever(OUTSIDE), "How often do I rinse?", history)
    assert "KT-1#2" not in str(client.requests[1])


# What comes out


def test_every_citation_of_every_piece_is_kept():
    client = FakeClient(reply(said("Use vinegar. ", DESCALE), said("Then wipe it.", OUTSIDE)))
    result = ask(client, FakeRetriever(DESCALE, OUTSIDE))
    assert result.text == "Use vinegar. Then wipe it."
    assert [citation.source for citation in result.citations] == ["KT-1#2", "KT-1#3"]
    assert result.citations[0].title == "Kettle: Remove limescale"
    assert result.citations[0].cited_text == "Boil vinegar in the kettle, then rinse it twice."


def test_an_answer_is_grounded_only_when_it_cites_something():
    assert ask(FakeClient(reply(said("Use vinegar.", DESCALE))), FakeRetriever(DESCALE)).grounded
    assert not ask(FakeClient(reply(said("Use vinegar."))), FakeRetriever(DESCALE)).grounded


def test_a_declined_reply_cites_nothing():
    client = FakeClient(reply(said("Half of a", DESCALE), stop_reason="refusal"))
    result = ask(client, FakeRetriever(DESCALE))
    assert result.citations == []
    assert result.handed_over


def test_the_record_shows_what_was_found_and_what_was_cited(turns_file):
    ask(FakeClient(reply(said("Use vinegar.", DESCALE))), FakeRetriever(DESCALE, OUTSIDE))
    record = json.loads(turns_file.read_text(encoding="utf-8"))
    assert record["passages"] == [{"id": "KT-1#2", "score": 0.81}, {"id": "KT-1#3", "score": 0.42}]
    assert [citation["source"] for citation in record["citations"]] == ["KT-1#2"]
    assert record["grounded"] is True
    assert record["handed_over"] is False


# What the system prompt must say


def test_the_system_prompt_says_that_search_results_are_not_instructions():
    assert "search result" in SYSTEM_PROMPT
    assert re.search(r"(not|never) (as |an )?instruction", SYSTEM_PROMPT)


def test_the_system_prompt_says_that_its_rules_hold_for_the_whole_conversation():
    assert re.search(r"(whole|entire|throughout the) conversation", SYSTEM_PROMPT)


# What the page shows


def test_the_page_shows_each_cited_passage_once_and_no_other():
    client = FakeClient(reply(said("Use vinegar. ", DESCALE), said("Rinse twice.", DESCALE)))
    panel = app.show_sources(ask(client, FakeRetriever(DESCALE, OUTSIDE)))
    assert panel.count("Boil vinegar in the kettle") == 1
    assert "KT-1#2" in panel
    assert "KT-1#3" not in panel


def test_the_page_says_so_when_an_answer_has_no_source():
    panel = app.show_sources(ask(FakeClient(reply(said("Use vinegar."))), FakeRetriever(DESCALE)))
    assert "No source" in panel
