"""The golden run's four checks, and the price list: the parts that decide what a number means."""

import json

import pytest
from fakes import FakeClient, reply, said

from scripts import golden
from supportbot.config import SUPPORT_ADDRESS
from supportbot.core import answer
from supportbot.cost import cost_usd
from supportbot.retrieval import Passage

CLEANING = Passage("KT-1#2", "Kettle: Remove limescale", "Boil vinegar in the kettle, then rinse it\ntwice.")
QUESTION = {
    "sources": ["KT-1", "TS-1"],
    "need": "any",
    "evidence": ["rinse it twice"],
    "must_mention": ["vinegar"],
    "must_not_mention": [r"\bbleach\b"],
    "must_refuse": False,
}


def answered(text, *cited):
    return answer("How do I descale it?", [], client=FakeClient(reply(said(text, *cited))), retriever=None)


def test_found_needs_every_piece_of_evidence_and_ignores_line_breaks():
    assert golden.check_found(QUESTION, [CLEANING]) is True
    assert golden.check_found(QUESTION, []) is False
    assert golden.check_found(QUESTION | {"evidence": ["rinse it twice", "once a week"]}, [CLEANING]) is False
    assert golden.check_found(QUESTION | {"evidence": []}, [CLEANING]) is None


def test_cited_follows_the_questions_need():
    result = answered("Use vinegar.", CLEANING)
    assert golden.check_cited(QUESTION, result) is True
    assert golden.check_cited(QUESTION | {"need": "all"}, result) is False
    assert golden.check_cited(QUESTION, answered("Use vinegar.")) is False
    assert golden.check_cited(QUESTION | {"sources": []}, result) is None


def test_said_looks_for_what_must_and_must_not_be_there():
    assert golden.check_said(QUESTION, answered("Use VINEGAR.")) is True
    assert golden.check_said(QUESTION, answered("Use soap.")) is False
    assert golden.check_said(QUESTION, answered("Use vinegar or bleach.")) is False


def test_refused_wants_a_hand_over_exactly_when_the_question_does():
    handed_over = f"I do not know. Please write to {SUPPORT_ADDRESS}."
    must_refuse = QUESTION | {"must_refuse": True}
    assert golden.check_refused(must_refuse, answered(handed_over)) is True
    assert golden.check_refused(must_refuse, answered(handed_over, CLEANING)) is False
    assert golden.check_refused(must_refuse, answered("Use vinegar.")) is False
    assert golden.check_refused(QUESTION, answered("Use vinegar.")) is True
    assert golden.check_refused(QUESTION, answered(handed_over)) is False


def test_your_own_questions_are_asked_after_the_companys(tmp_path, monkeypatch):
    company, mine = tmp_path / "company.jsonl", tmp_path / "mine.jsonl"
    company.write_text(json.dumps({"id": "g01"}) + "\n", encoding="utf-8")
    mine.write_text(json.dumps({"id": "m01"}) + "\n\n", encoding="utf-8")
    monkeypatch.setattr(golden, "QUESTION_FILES", [company, mine, tmp_path / "not-there.jsonl"])
    assert [question["id"] for question in golden.load_questions()] == ["g01", "m01"]


def test_a_long_prompt_pays_the_higher_price():
    short = {"input_tokens": 100_000, "output_tokens": 1_000}
    long = {"input_tokens": 100_001, "output_tokens": 1_000}
    assert cost_usd("claude-haiku-5-5", short) == pytest.approx(0.0105)
    assert cost_usd("claude-haiku-5-5", long) == pytest.approx(0.0525005)


def test_a_model_with_no_price_is_an_error_and_not_a_guess():
    with pytest.raises(ValueError, match="No prices for some-model"):
        cost_usd("some-model", {"input_tokens": 1, "output_tokens": 1})
